"""Knowledge-based Wumpus World simulation using logical reasoning and BFS pathfinding."""

from collections import deque

DIRECTIONS = ("East", "North", "West", "South")
DIRECTION_DELTAS = {
    "East": (1, 0),
    "North": (0, 1),
    "West": (-1, 0),
    "South": (0, -1),
}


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


# Manage the hidden 4x4 Wumpus World environment and generate percepts for the agent.
class WumpusWorld:
    # Initialize the 4x4 cave layout while keeping hazard locations hidden from the agent.
    def __init__(
        self,
        grid_size=4,
        wumpus_position=(1, 3),
        pit_positions=None,
        gold_position=(2, 3),
    ):
        self.grid_size = grid_size
        self._wumpus_position = wumpus_position
        self._pit_positions = set(pit_positions) if pit_positions is not None else {(3, 1), (3, 3)}
        self._gold_position = gold_position

        self.agent_position = (1, 1)
        self.agent_direction = "East"
        self.agent_alive = True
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
        elif self.wumpus_alive and self.agent_position == self._wumpus_position:
            self.agent_alive = False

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

    # Render the actual cave layout for post-simulation verification only.
    def format_actual_cave(self):
        lines = []
        for row_index in range(self.grid_size, 0, -1):
            row_cells = []
            for column_index in range(1, self.grid_size + 1):
                cell = (column_index, row_index)
                markers = []
                if cell == (1, 1):
                    markers.append("Start")
                if cell == self._wumpus_position:
                    markers.append("Wumpus" if self.wumpus_alive else "DeadW")
                if cell in self._pit_positions:
                    markers.append("Pit")
                if cell == self._gold_position:
                    markers.append("Gold" if not self.gold_collected else "Gold(Taken)")
                if cell == self.agent_position and not self.climbed_out:
                    markers.append("Agent")

                label = ",".join(markers) if markers else "."
                row_cells.append(f"{label:^12}")
            lines.append(f"Row {row_index} | " + " | ".join(row_cells))

        separator = "      +" + "+".join(["--------------"] * self.grid_size)
        column_labels = "        " + "   ".join(
            f"{f'Col {col}':^12}" for col in range(1, self.grid_size + 1)
        )
        return "\n".join([separator] + lines + [separator, column_labels])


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
        self.action_count = 0

    # Update logical knowledge from the current percepts and infer newly safe or risky cells.
    def update_knowledge(self, percepts):
        self.current_percepts = percepts
        adjacent_cells = get_adjacent_cells(self.position, self.grid_size)
        reasoning_notes = []

        previous_safe = set(self.safe_cells)
        previous_possible_pits = set(self.possible_pits)
        previous_possible_wumpuses = set(self.possible_wumpuses)
        previous_confirmed_pits = set(self.confirmed_pits)
        previous_confirmed_wumpus = self.confirmed_wumpus

        if percepts["scream"]:
            self.wumpus_alive = False
            self.possible_wumpuses.clear()
            self.confirmed_wumpus = None
            self.stench_constraints.clear()
            for column_index in range(1, self.grid_size + 1):
                for row_index in range(1, self.grid_size + 1):
                    self.no_wumpus_cells.add((column_index, row_index))
            reasoning_notes.append(
                "Heard Scream: Wumpus is dead, so all cells are now Wumpus-free."
            )

        # Rule 1: No breeze means none of the adjacent squares contain a pit.
        if not percepts["breeze"]:
            for neighbor_cell in adjacent_cells:
                self.no_pit_cells.add(neighbor_cell)
                self.possible_pits.discard(neighbor_cell)
            reasoning_notes.append(
                f"No Breeze at {self.position}: neighbors {adjacent_cells} have no pit."
            )
        else:
            # Rule 3: Breeze means at least one unverified adjacent square may hold a pit.
            pit_candidates = {
                cell for cell in adjacent_cells if cell not in self.no_pit_cells
            }
            if pit_candidates:
                self.breeze_constraints.append(pit_candidates)
                self.possible_pits.update(pit_candidates - self.confirmed_pits)
                reasoning_notes.append(
                    f"Breeze at {self.position}: possible pit in {sorted(pit_candidates)}."
                )

        # Rule 2: No stench means none of the adjacent squares contain the Wumpus.
        if not percepts["stench"]:
            for neighbor_cell in adjacent_cells:
                self.no_wumpus_cells.add(neighbor_cell)
                self.possible_wumpuses.discard(neighbor_cell)
            reasoning_notes.append(
                f"No Stench at {self.position}: neighbors {adjacent_cells} have no Wumpus."
            )
        elif self.wumpus_alive:
            # Rule 4: Stench means at least one unverified adjacent square may hold the Wumpus.
            wumpus_candidates = {
                cell for cell in adjacent_cells if cell not in self.no_wumpus_cells
            }
            if wumpus_candidates:
                self.stench_constraints.append(wumpus_candidates)
                self.possible_wumpuses.update(wumpus_candidates)
                reasoning_notes.append(
                    f"Stench at {self.position}: possible Wumpus in {sorted(wumpus_candidates)}."
                )

        # Refine pit and Wumpus deductions using accumulated constraints.
        self._refine_hazard_deductions(reasoning_notes)
        self.infer_safe_cells()

        newly_safe = sorted(self.safe_cells - previous_safe)
        new_possible_pits = sorted(self.possible_pits - previous_possible_pits)
        new_possible_wumpuses = sorted(
            self.possible_wumpuses - previous_possible_wumpuses
        )
        new_confirmed_pits = sorted(self.confirmed_pits - previous_confirmed_pits)

        if newly_safe:
            reasoning_notes.append(f"Newly inferred SAFE cells: {newly_safe}")
        if new_possible_pits:
            reasoning_notes.append(
                f"Newly marked possible pit cells: {new_possible_pits}"
            )
        if new_confirmed_pits:
            reasoning_notes.append(
                f"Confirmed PIT locations by elimination: {new_confirmed_pits}"
            )
        if new_possible_wumpuses:
            reasoning_notes.append(
                f"Newly marked possible Wumpus cells: {new_possible_wumpuses}"
            )
        if (
            self.confirmed_wumpus is not None
            and self.confirmed_wumpus != previous_confirmed_wumpus
        ):
            reasoning_notes.append(
                f"Confirmed WUMPUS location by elimination: {self.confirmed_wumpus}"
            )

        return reasoning_notes

    # Eliminate ruled-out candidates from breeze and stench constraints to confirm hazards.
    def _refine_hazard_deductions(self, reasoning_notes):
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

        # Keep possible_pits consistent with any newly confirmed pit-free cells.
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
                    reasoning_notes.append(
                        f"Only one cell matches all stench clues; non-Wumpus cells updated."
                    )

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
                # Restrict BFS expansion strictly to squares proven safe by reasoning.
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
            self.action_count += 1
            print(f"  Action: Turn Left -> now facing {self.direction}")
        elif turn_steps == 3:
            self.environment.turn_right()
            self.direction = self.environment.agent_direction
            self.action_count += 1
            print(f"  Action: Turn Right -> now facing {self.direction}")
        elif turn_steps == 2:
            self.environment.turn_left()
            self.direction = self.environment.agent_direction
            self.action_count += 1
            print(f"  Action: Turn Left -> now facing {self.direction}")
            self.environment.turn_left()
            self.direction = self.environment.agent_direction
            self.action_count += 1
            print(f"  Action: Turn Left -> now facing {self.direction}")

    # Move the agent forward one square and update its tracked state.
    def move(self):
        moved = self.environment.move_forward()
        self.action_count += 1
        if moved:
            self.position = self.environment.agent_position
            self.visited_cells.add(self.position)
            print(f"  Action: Move Forward -> arrived at {self.position}")
        else:
            print(f"  Action: Move Forward -> Bump! Blocked at {self.position}")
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
            self.action_count += 1
            print(f"  Action: Grab Gold at {self.position}")
            return True
        return False

    # Shoot the arrow toward a suspected or confirmed Wumpus and update knowledge on outcome.
    def shoot_arrow(self, target_wumpus_cell):
        if not self.has_arrow:
            return False

        # Find a safe vantage cell aligned horizontally or vertically with target_wumpus_cell.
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
            print(f"  BFS Route to shooting vantage point: {best_route}")
            self.follow_route(best_route)

        self.turn_toward(best_direction)
        hit_wumpus = self.environment.shoot_arrow()
        self.has_arrow = False
        self.action_count += 1
        print(f"  Action: Shoot Arrow {best_direction} from {self.position}")

        if hit_wumpus:
            self.wumpus_alive = False
            percepts = self.environment.get_percepts()
            notes = self.update_knowledge(percepts)
            for note in notes:
                print(f"  Reasoning: {note}")
        else:
            # No scream means no living Wumpus lies along the arrow's line of fire.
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
            print("  Reasoning: No scream heard; cells along arrow path are Wumpus-free.")
        return True

    # Climb out of the cave once back at (1, 1).
    def climb(self):
        if self.environment.climb():
            self.climbed_out = True
            if self.position == (1, 1):
                self.returned_to_start = True
            self.action_count += 1
            print(f"  Action: Climb out of the cave from {self.position}")
            return True
        return False

    # Execute the full explore -> collect gold -> return home -> climb simulation loop.
    def run_simulation(self, max_steps=50):
        print("==================================================")
        print("         WUMPUS WORLD KNOWLEDGE-BASED AGENT")
        print("==================================================")
        print(f"Starting Position: {self.position}, Facing: {self.direction}\n")

        step_number = 0
        while step_number < max_steps and self.environment.agent_alive and not self.climbed_out:
            step_number += 1
            print(f"--- Step {step_number} (At {self.position}, Facing {self.direction}) ---")

            percepts = self.environment.get_percepts()
            active_percepts = [name for name, active in percepts.items() if active]
            print(
                f"  Percepts: {active_percepts if active_percepts else ['None (clear)']}"
            )

            reasoning_notes = self.update_knowledge(percepts)
            for note in reasoning_notes:
                print(f"  Reasoning: {note}")

            if percepts["glitter"] and not self.has_gold:
                self.grab_gold()

            if self.has_gold:
                if self.position == (1, 1):
                    self.returned_to_start = True
                    print("  Reasoning: Gold collected and returned to (1, 1); climbing out.")
                    self.climb()
                    break

                home_route = self.find_path_bfs(self.position, (1, 1))
                if not home_route:
                    print("  Reasoning: No known-safe BFS route back to (1, 1).")
                    break

                print(f"  BFS Route Home to (1, 1): {home_route}")
                self.follow_route(home_route)
                if self.position == (1, 1):
                    self.returned_to_start = True
                    self.climb()
                    break
                continue

            target_cell, exploration_route = self.find_nearest_unvisited_safe_route()
            if target_cell is not None and exploration_route:
                print(
                    f"  BFS Route to Nearest Unvisited Safe Cell {target_cell}: {exploration_route}"
                )
                self.follow_route(exploration_route)
            elif self.has_arrow and self.wumpus_alive and self.possible_wumpuses:
                shot_target = (
                    self.confirmed_wumpus
                    if self.confirmed_wumpus is not None
                    else next(iter(sorted(self.possible_wumpuses)))
                )
                print(
                    f"  Reasoning: No unvisited safe cells left; shooting arrow at suspected Wumpus {shot_target}."
                )
                if not self.shoot_arrow(shot_target):
                    print("  Reasoning: Cannot align safely to shoot; returning to (1, 1).")
                    retreat_route = self.find_path_bfs(self.position, (1, 1))
                    if retreat_route:
                        print(f"  BFS Retreat Route to (1, 1): {retreat_route}")
                        self.follow_route(retreat_route)
                    self.climb()
                    break
            else:
                print("  Reasoning: No remaining safe cells to explore; retreating safely.")
                if self.position != (1, 1):
                    retreat_route = self.find_path_bfs(self.position, (1, 1))
                    if retreat_route:
                        print(f"  BFS Retreat Route to (1, 1): {retreat_route}")
                        self.follow_route(retreat_route)
                if self.position == (1, 1):
                    self.returned_to_start = True
                    self.climb()
                break

        print("\n==================================================")
        print("                 SIMULATION SUMMARY")
        print("==================================================")
        print(f"Gold Collected          : {self.has_gold}")
        print(f"Returned Safely to (1,1): {self.returned_to_start}")
        print(f"Climbed Out Safely      : {self.climbed_out}")
        print(f"Agent Alive             : {self.environment.agent_alive}")
        print(f"Total Actions Taken     : {self.action_count}")
        print(f"Visited Safe Cells      : {sorted(self.visited_cells)}")
        print(f"Known Safe Cells        : {sorted(self.safe_cells)}")
        print(f"Confirmed Pits          : {sorted(self.confirmed_pits)}")
        print(f"Confirmed Wumpus        : {self.confirmed_wumpus}")

        if self.has_gold and self.returned_to_start and self.climbed_out and self.environment.agent_alive:
            print("Final Result            : SUCCESS - Agent collected the gold and escaped safely!")
        else:
            print("Final Result            : INCOMPLETE - Agent did not complete the mission.")

        print("\nActual Environment (Revealed After Simulation for Verification):")
        print(self.environment.format_actual_cave())


# Create the reproducible Wumpus World environment and run the knowledge-based agent.
def main():
    world = WumpusWorld(
        grid_size=4,
        wumpus_position=(1, 3),
        pit_positions={(3, 1), (3, 3)},
        gold_position=(2, 3),
    )
    agent = Agent(world)
    agent.run_simulation()


if __name__ == "__main__":
    main()
