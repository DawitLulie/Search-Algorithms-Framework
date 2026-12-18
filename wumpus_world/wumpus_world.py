"""Knowledge-based Wumpus World simulation using logical reasoning and BFS pathfinding."""

from collections import deque

DIRECTIONS = ("East", "North", "West", "South")
DIRECTION_DELTAS = {
    "East": (1, 0),
    "North": (0, 1),
    "West": (-1, 0),
    "South": (0, -1),
}

FIXED_WUMPUS_POSITION = (1, 3)
FIXED_PIT_POSITIONS = {(3, 1), (3, 3)}


# Return orthogonally adjacent coordinates within the grid boundaries.
def get_adjacent_cells(cell, grid_size=4):
    column_index, row_index = cell
    candidate_cells = [
        (column_index + 1, row_index),
        (column_index, row_index + 1),
        (column_index - 1, row_index),
        (column_index, row_index - 1),
    ]
    return [
        (next_column, next_row)
        for next_column, next_row in candidate_cells
        if 1 <= next_column <= grid_size and 1 <= next_row <= grid_size
    ]


# Format a list of coordinate tuples as a clean route string.
def format_route(route):
    return " -> ".join(f"({cell[0]},{cell[1]})" for cell in route)


# Prompt the user for a valid gold position inside the 4x4 grid, avoiding start and hazards.
def prompt_gold_position(
    grid_size=4,
    start_position=(1, 1),
    wumpus_position=FIXED_WUMPUS_POSITION,
    pit_positions=FIXED_PIT_POSITIONS,
):
    occupied_cells = {wumpus_position} | set(pit_positions)

    print("========== WUMPUS WORLD ==========\n")
    print(
        f"Grid Size         : {grid_size} x {grid_size} "
        f"(coordinates: (x, y) = (column, row), 1-{grid_size})"
    )
    print(f"Starting Position : {start_position}\n")

    while True:
        raw_row = input(f"Enter gold row (y, 1-{grid_size}): ").strip()
        raw_column = input(f"Enter gold column (x, 1-{grid_size}): ").strip()

        try:
            row_value = int(raw_row)
            column_value = int(raw_column)
        except ValueError:
            print("Invalid input. Please enter valid integers for row and column.\n")
            continue

        if not (1 <= row_value <= grid_size and 1 <= column_value <= grid_size):
            print(
                f"Position out of bounds. Enter row and column between 1 and {grid_size}.\n"
            )
            continue

        candidate_position = (column_value, row_value)
        if candidate_position == start_position:
            print(
                f"Gold cannot be placed at the starting position {start_position}. "
                "Enter another position.\n"
            )
            continue
        if candidate_position in occupied_cells:
            print("This position is already occupied. Enter another position.\n")
            continue

        return candidate_position


# Manage the hidden 4x4 Wumpus World environment and generate percepts for the agent.
class WumpusWorld:
    # Initialize the 4x4 cave layout while keeping hazard locations hidden from the agent.
    def __init__(
        self,
        grid_size=4,
        wumpus_position=FIXED_WUMPUS_POSITION,
        pit_positions=None,
        gold_position=(2, 3),
    ):
        self.grid_size = grid_size
        self._wumpus_position = wumpus_position
        self._pit_positions = (
            set(pit_positions) if pit_positions is not None else set(FIXED_PIT_POSITIONS)
        )
        self._gold_position = gold_position

        self.agent_position = (1, 1)
        self.agent_direction = "East"
        self.agent_alive = True
        self.death_cause = None
        self.wumpus_alive = True
        self.gold_collected = False
        self.has_arrow = True
        self.climbed_out = False

        self._last_bump = False
        self._last_scream = False

    # Generate percepts strictly from orthogonal neighbors and current agent state.
    def get_percepts(self):
        adjacent_cells = get_adjacent_cells(self.agent_position, self.grid_size)

        stench_detected = (
            self.wumpus_alive and self._wumpus_position in adjacent_cells
        )
        breeze_detected = any(
            neighbor_cell in self._pit_positions for neighbor_cell in adjacent_cells
        )
        glitter_detected = (
            not self.gold_collected and self.agent_position == self._gold_position
        )

        return {
            "stench": stench_detected,
            "breeze": breeze_detected,
            "glitter": glitter_detected,
            "bump": self._last_bump,
            "scream": self._last_scream,
        }

    # Move the agent one square forward in its current direction and check hazards or walls.
    def move_forward(self):
        self._last_bump = False
        self._last_scream = False

        if not self.agent_alive or self.climbed_out:
            return False

        delta_column, delta_row = DIRECTION_DELTAS[self.agent_direction]
        next_column = self.agent_position[0] + delta_column
        next_row = self.agent_position[1] + delta_row

        if not (1 <= next_column <= self.grid_size and 1 <= next_row <= self.grid_size):
            self._last_bump = True
            return False

        self.agent_position = (next_column, next_row)

        if self.agent_position in self._pit_positions:
            self.agent_alive = False
            self.death_cause = "pit"
        elif self.wumpus_alive and self.agent_position == self._wumpus_position:
            self.agent_alive = False
            self.death_cause = "wumpus"

        return True

    # Rotate the agent 90 degrees counter-clockwise.
    def turn_left(self):
        self._last_bump = False
        self._last_scream = False
        current_index = DIRECTIONS.index(self.agent_direction)
        self.agent_direction = DIRECTIONS[(current_index + 1) % 4]

    # Rotate the agent 90 degrees clockwise.
    def turn_right(self):
        self._last_bump = False
        self._last_scream = False
        current_index = DIRECTIONS.index(self.agent_direction)
        self.agent_direction = DIRECTIONS[(current_index - 1) % 4]

    # Pick up the gold if the agent is currently on the gold square.
    def grab_gold(self):
        self._last_bump = False
        self._last_scream = False
        if not self.gold_collected and self.agent_position == self._gold_position:
            self.gold_collected = True
            return True
        return False

    # Fire the single arrow straight ahead; emit a scream if it hits the living Wumpus.
    def shoot_arrow(self):
        self._last_bump = False
        self._last_scream = False

        if not self.has_arrow or not self.agent_alive:
            return False

        self.has_arrow = False
        delta_column, delta_row = DIRECTION_DELTAS[self.agent_direction]
        scan_column, scan_row = self.agent_position

        while True:
            scan_column += delta_column
            scan_row += delta_row
            if not (1 <= scan_column <= self.grid_size and 1 <= scan_row <= self.grid_size):
                break
            if self.wumpus_alive and (scan_column, scan_row) == self._wumpus_position:
                self.wumpus_alive = False
                self._last_scream = True
                return True

        return False

    # Climb out of the cave when the agent is at the starting square (1, 1).
    def climb(self):
        self._last_bump = False
        self._last_scream = False
        if self.agent_position == (1, 1) and self.agent_alive:
            self.climbed_out = True
            return True
        return False


# Knowledge-based agent that reasons over percepts and uses BFS to travel through safe cells.
class Agent:
    # Initialize the agent's internal knowledge base without access to hidden hazards.
    def __init__(self, environment):
        self.environment = environment
        self.grid_size = environment.grid_size

        self.position = (1, 1)
        self.direction = "East"
        self.visited_cells = {(1, 1)}
        self.safe_cells = {(1, 1)}
        self.no_pit_cells = {(1, 1)}
        self.no_wumpus_cells = {(1, 1)}

        self.possible_pits = set()
        self.confirmed_pits = set()
        self.possible_wumpuses = set()
        self.confirmed_wumpus = None

        self.breeze_constraints = []
        self.stench_constraints = []

        self.current_percepts = {}
        self.has_gold = False
        self.has_arrow = True
        self.wumpus_alive = True
        self.returned_to_start = False
        self.climbed_out = False
        self.path_taken = [(1, 1)]

    # Update logical knowledge from the current percepts and infer newly safe or risky cells.
    def update_knowledge(self, percepts):
        self.current_percepts = percepts
        adjacent_cells = get_adjacent_cells(self.position, self.grid_size)

        if percepts["scream"]:
            self.wumpus_alive = False
            self.possible_wumpuses.clear()
            self.confirmed_wumpus = None
            self.stench_constraints.clear()
            for column_index in range(1, self.grid_size + 1):
                for row_index in range(1, self.grid_size + 1):
                    self.no_wumpus_cells.add((column_index, row_index))

        # Rule 1: No breeze means none of the adjacent squares contain a pit.
        if not percepts["breeze"]:
            for neighbor_cell in adjacent_cells:
                self.no_pit_cells.add(neighbor_cell)
                self.possible_pits.discard(neighbor_cell)
        else:
            # Rule 3: Breeze means at least one unverified adjacent square may hold a pit.
            pit_candidates = {
                cell for cell in adjacent_cells if cell not in self.no_pit_cells
            }
            if pit_candidates:
                self.breeze_constraints.append(pit_candidates)
                self.possible_pits.update(pit_candidates - self.confirmed_pits)

        # Rule 2: No stench means none of the adjacent squares contain the Wumpus.
        if not percepts["stench"]:
            for neighbor_cell in adjacent_cells:
                self.no_wumpus_cells.add(neighbor_cell)
                self.possible_wumpuses.discard(neighbor_cell)
        elif self.wumpus_alive:
            # Rule 4: Stench means at least one unverified adjacent square may hold the Wumpus.
            wumpus_candidates = {
                cell for cell in adjacent_cells if cell not in self.no_wumpus_cells
            }
            if wumpus_candidates:
                self.stench_constraints.append(wumpus_candidates)
                self.possible_wumpuses.update(wumpus_candidates)

        self._refine_hazard_deductions()
        self.infer_safe_cells()

    # Eliminate ruled-out candidates from breeze and stench constraints to confirm hazards.
    def _refine_hazard_deductions(self):
        updated_breeze_constraints = []
        for candidate_set in self.breeze_constraints:
            remaining_candidates = candidate_set - self.no_pit_cells
            if len(remaining_candidates) == 1:
                confirmed_cell = next(iter(remaining_candidates))
                self.confirmed_pits.add(confirmed_cell)
                self.possible_pits.discard(confirmed_cell)
            if remaining_candidates:
                updated_breeze_constraints.append(remaining_candidates)
        self.breeze_constraints = updated_breeze_constraints

        self.possible_pits -= self.no_pit_cells
        self.possible_pits -= self.confirmed_pits

        if not self.wumpus_alive:
            return

        # Since only one Wumpus exists, it must lie in the intersection of all active stenches.
        if self.stench_constraints:
            active_sets = [
                candidate_set - self.no_wumpus_cells
                for candidate_set in self.stench_constraints
            ]
            active_sets = [candidate_set for candidate_set in active_sets if candidate_set]
            self.stench_constraints = active_sets

            if active_sets:
                common_candidates = set.intersection(*active_sets)
                if common_candidates:
                    self.possible_wumpuses = set(common_candidates)
                if len(common_candidates) == 1 and self.confirmed_wumpus is None:
                    self.confirmed_wumpus = next(iter(common_candidates))
                    for column_index in range(1, self.grid_size + 1):
                        for row_index in range(1, self.grid_size + 1):
                            cell = (column_index, row_index)
                            if cell != self.confirmed_wumpus:
                                self.no_wumpus_cells.add(cell)

        self.possible_wumpuses -= self.no_wumpus_cells

    # Mark a square safe only when evidence proves both pit-free and Wumpus-free status.
    def infer_safe_cells(self):
        for column_index in range(1, self.grid_size + 1):
            for row_index in range(1, self.grid_size + 1):
                cell = (column_index, row_index)
                is_pit_free = cell in self.no_pit_cells
                is_wumpus_free = (not self.wumpus_alive) or (
                    cell in self.no_wumpus_cells
                )
                if is_pit_free and is_wumpus_free:
                    self.safe_cells.add(cell)

    # Reconstruct the shortest safe path from start_cell to target_cell using parent_map.
    def reconstruct_path(self, parent_map, start_cell, target_cell):
        if target_cell not in parent_map:
            return []
        route = []
        trace_cell = target_cell
        while trace_cell is not None:
            route.append(trace_cell)
            trace_cell = parent_map[trace_cell]
        route.reverse()
        if route[0] != start_cell:
            return []
        return route

    # Plan a shortest path from start_cell to target_cell through known-safe squares only.
    def find_path_bfs(self, start_cell, target_cell):
        if start_cell not in self.safe_cells or target_cell not in self.safe_cells:
            return []

        frontier_queue = deque([start_cell])
        visited_bfs = {start_cell}
        parent_map = {start_cell: None}

        while frontier_queue:
            current_cell = frontier_queue.popleft()
            if current_cell == target_cell:
                return self.reconstruct_path(parent_map, start_cell, target_cell)

            for neighbor_cell in get_adjacent_cells(current_cell, self.grid_size):
                if neighbor_cell in self.safe_cells and neighbor_cell not in visited_bfs:
                    visited_bfs.add(neighbor_cell)
                    parent_map[neighbor_cell] = current_cell
                    frontier_queue.append(neighbor_cell)

        return []

    # Find the nearest unvisited known-safe square and its BFS route from current position.
    def find_nearest_unvisited_safe_route(self):
        frontier_queue = deque([self.position])
        visited_bfs = {self.position}
        parent_map = {self.position: None}

        while frontier_queue:
            current_cell = frontier_queue.popleft()
            if current_cell not in self.visited_cells and current_cell in self.safe_cells:
                route = self.reconstruct_path(parent_map, self.position, current_cell)
                return current_cell, route

            for neighbor_cell in get_adjacent_cells(current_cell, self.grid_size):
                if neighbor_cell in self.safe_cells and neighbor_cell not in visited_bfs:
                    visited_bfs.add(neighbor_cell)
                    parent_map[neighbor_cell] = current_cell
                    frontier_queue.append(neighbor_cell)

        return None, []

    # Turn the agent with minimal 90-degree rotations to face desired_direction.
    def turn_toward(self, desired_direction):
        current_index = DIRECTIONS.index(self.direction)
        desired_index = DIRECTIONS.index(desired_direction)
        turn_steps = (desired_index - current_index) % 4

        if turn_steps == 1:
            self.environment.turn_left()
            self.direction = self.environment.agent_direction
        elif turn_steps == 3:
            self.environment.turn_right()
            self.direction = self.environment.agent_direction
        elif turn_steps == 2:
            self.environment.turn_left()
            self.direction = self.environment.agent_direction
            self.environment.turn_left()
            self.direction = self.environment.agent_direction

    # Move the agent forward one square and record the new position if movement succeeds.
    def move(self):
        moved = self.environment.move_forward()
        if moved:
            self.position = self.environment.agent_position
            self.visited_cells.add(self.position)
            self.path_taken.append(self.position)
        return moved

    # Follow a planned safe BFS route step by step.
    def follow_route(self, route):
        for next_cell in route[1:]:
            if next_cell not in self.safe_cells:
                return False
            delta_column = next_cell[0] - self.position[0]
            delta_row = next_cell[1] - self.position[1]
            desired_direction = None
            for direction_name, offset in DIRECTION_DELTAS.items():
                if offset == (delta_column, delta_row):
                    desired_direction = direction_name
                    break
            if desired_direction is None:
                return False
            self.turn_toward(desired_direction)
            if not self.move():
                return False
        return True

    # Collect the gold when glitter is perceived.
    def grab_gold(self):
        if self.environment.grab_gold():
            self.has_gold = True
            return True
        return False

    # Shoot the arrow toward a suspected or confirmed Wumpus and update knowledge on outcome.
    def shoot_arrow(self, target_wumpus_cell):
        if not self.has_arrow:
            return False

        best_route = None
        best_direction = None
        for safe_cell in sorted(self.safe_cells):
            same_row = safe_cell[1] == target_wumpus_cell[1]
            same_col = safe_cell[0] == target_wumpus_cell[0]
            if not (same_row or same_col):
                continue

            route = self.find_path_bfs(self.position, safe_cell)
            if route and (best_route is None or len(route) < len(best_route)):
                best_route = route
                if same_col:
                    best_direction = (
                        "North" if target_wumpus_cell[1] > safe_cell[1] else "South"
                    )
                else:
                    best_direction = (
                        "East" if target_wumpus_cell[0] > safe_cell[0] else "West"
                    )

        if best_route is None:
            return False

        if len(best_route) > 1:
            self.follow_route(best_route)

        self.turn_toward(best_direction)
        hit_wumpus = self.environment.shoot_arrow()
        self.has_arrow = False

        if hit_wumpus:
            self.wumpus_alive = False
            percepts = self.environment.get_percepts()
            self.update_knowledge(percepts)
        else:
            delta_column, delta_row = DIRECTION_DELTAS[best_direction]
            scan_column, scan_row = self.position
            while True:
                scan_column += delta_column
                scan_row += delta_row
                if not (1 <= scan_column <= self.grid_size and 1 <= scan_row <= self.grid_size):
                    break
                self.no_wumpus_cells.add((scan_column, scan_row))
                self.possible_wumpuses.discard((scan_column, scan_row))
            self.infer_safe_cells()
        return True

    # Climb out of the cave once back at (1, 1).
    def climb(self):
        if self.environment.climb():
            self.climbed_out = True
            if self.position == (1, 1):
                self.returned_to_start = True
            return True
        return False

    # Run the knowledge-based exploration and return a structured result summary.
    def run_simulation(self, max_steps=50):
        loop_count = 0
        no_safe_path = False

        while loop_count < max_steps and self.environment.agent_alive and not self.climbed_out:
            loop_count += 1
            percepts = self.environment.get_percepts()
            self.update_knowledge(percepts)

            if percepts["glitter"] and not self.has_gold:
                self.grab_gold()

            if self.has_gold:
                if self.position == (1, 1):
                    self.returned_to_start = True
                    self.climb()
                    break

                home_route = self.find_path_bfs(self.position, (1, 1))
                if not home_route:
                    no_safe_path = True
                    break

                self.follow_route(home_route)
                if self.position == (1, 1):
                    self.returned_to_start = True
                    self.climb()
                    break
                continue

            target_cell, exploration_route = self.find_nearest_unvisited_safe_route()
            if target_cell is not None and exploration_route:
                self.follow_route(exploration_route)
            elif self.has_arrow and self.wumpus_alive and self.possible_wumpuses:
                shot_target = (
                    self.confirmed_wumpus
                    if self.confirmed_wumpus is not None
                    else next(iter(sorted(self.possible_wumpuses)))
                )
                if not self.shoot_arrow(shot_target):
                    retreat_route = self.find_path_bfs(self.position, (1, 1))
                    if retreat_route:
                        self.follow_route(retreat_route)
                    self.climb()
                    no_safe_path = True
                    break
            else:
                if self.position != (1, 1):
                    retreat_route = self.find_path_bfs(self.position, (1, 1))
                    if retreat_route:
                        self.follow_route(retreat_route)
                if self.position == (1, 1):
                    self.returned_to_start = True
                    self.climb()
                no_safe_path = True
                break

        if not self.environment.agent_alive:
            if self.environment.death_cause == "wumpus":
                status_text = "FAILURE - Wumpus"
                result_message = "Agent was killed by the Wumpus."
            else:
                status_text = "FAILURE - Pit"
                result_message = "Agent fell into a pit."
        elif self.has_gold and self.returned_to_start and self.climbed_out:
            status_text = "SUCCESS"
            result_message = "Agent collected the gold and returned safely to (1, 1)!"
        elif self.has_gold:
            status_text = "SUCCESS"
            result_message = "Agent collected the gold!"
        elif loop_count >= max_steps:
            status_text = "FAILURE - Time Limit"
            result_message = "Agent reached the maximum allowed steps without finding the gold."
        elif no_safe_path:
            status_text = "FAILURE - No Safe Path"
            result_message = "Agent could not find a safe route to the gold."
        else:
            status_text = "FAILURE - No Safe Path"
            result_message = "Agent could not find a safe route to the gold."

        return {
            "start_position": (1, 1),
            "status": status_text,
            "result": result_message,
            "path": list(self.path_taken),
            "total_steps": len(self.path_taken) - 1,
        }


# Print the final simulation outcome in a clean, result-oriented format.
def display_simulation_result(result, gold_position):
    print("\n========== WUMPUS WORLD RESULT ==========\n")
    print(f"Starting Position : {result['start_position']}")
    print(f"Gold Position     : {gold_position}")
    print(f"Status            : {result['status']}")
    print(f"Result            : {result['result']}")
    print(f"Path              : {format_route(result['path'])}")
    print(f"Total Steps       : {result['total_steps']}")
    print("\n=========================================")


# Ask the user for the gold position, run Wumpus World, and display the final result.
def main():
    gold_position = prompt_gold_position()
    world = WumpusWorld(
        grid_size=4,
        wumpus_position=FIXED_WUMPUS_POSITION,
        pit_positions=FIXED_PIT_POSITIONS,
        gold_position=gold_position,
    )
    agent = Agent(world)
    result = agent.run_simulation()
    display_simulation_result(result, gold_position)


if __name__ == "__main__":
    main()
