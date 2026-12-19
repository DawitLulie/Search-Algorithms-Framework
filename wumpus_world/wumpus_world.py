"""Core Wumpus World simulation using Knowledge-Based Reasoning and BFS."""

from collections import deque


# Return valid orthogonal neighbors (up, down, left, right) inside the 4x4 grid.
def get_adjacent_cells(cell, grid_size=4):
    row, column = cell
    neighbors = [
        (row, column + 1),
        (row + 1, column),
        (row, column - 1),
        (row - 1, column),
    ]
    return [
        (next_row, next_col)
        for next_row, next_col in neighbors
        if 1 <= next_row <= grid_size and 1 <= next_col <= grid_size
    ]


# Initialize the 4x4 Wumpus World environment with fixed hidden hazards and user gold.
def create_environment(gold_position=None):
    return {
        "grid_size": 4,
        "start_position": (1, 1),
        "wumpus_position": (1, 3),
        "pit_positions": {(3, 1), (3, 3)},
        "gold_position": gold_position,
    } 


# Generate percepts for the agent's current cell without revealing hidden locations.
def get_percepts(environment, position):
    neighbors = get_adjacent_cells(position, environment["grid_size"])
    return {
        "breeze": any(cell in environment["pit_positions"] for cell in neighbors),
        "stench": environment["wumpus_position"] in neighbors,
        "glitter": position == environment["gold_position"],
    }


# Update the agent's knowledge using percepts
def update_knowledge(knowledge, position, percepts, grid_size=4):
    knowledge["visited"].add(position)
    knowledge["safe"].add(position)
    knowledge["no_pit"].add(position)
    knowledge["no_wumpus"].add(position)

    neighbors = get_adjacent_cells(position, grid_size)

    # Apply pit rules: no breeze clears all neighbors; breeze marks unverified ones risky.
    if not percepts["breeze"]:
        for cell in neighbors:
            knowledge["no_pit"].add(cell)
            knowledge["possible_pits"].discard(cell)
    else:
        for cell in neighbors:
            if cell not in knowledge["no_pit"]:
                knowledge["possible_pits"].add(cell)

    # Apply Wumpus rules: no stench clears all neighbors; stench marks unverified ones risky.
    if not percepts["stench"]:
        for cell in neighbors:
            knowledge["no_wumpus"].add(cell)
            knowledge["possible_wumpus"].discard(cell)
    else:
        for cell in neighbors:
            if cell not in knowledge["no_wumpus"]:
                knowledge["possible_wumpus"].add(cell)

    # Mark a neighbor safe only when evidence proves it has neither a pit nor a Wumpus.
    for cell in neighbors:
        if cell in knowledge["no_pit"] and cell in knowledge["no_wumpus"]:
            knowledge["safe"].add(cell)


# Breadth-First Search (BFS)
# Find the shortest path from start_cell to the nearest unvisited safe cell.
def find_path_bfs(start_cell, safe_cells, visited_cells, grid_size=4):
    # Initialize FIFO queue, visited tracker, and parent dictionary for path reconstruction.
    queue = deque([start_cell])
    visited_bfs = {start_cell}
    parent_map = {start_cell: None}

    while queue:
        current_cell = queue.popleft()

        # Stop as soon as BFS reaches an unexplored safe square.
        if current_cell not in visited_cells and current_cell in safe_cells:
            path = []
            trace_cell = current_cell
            while trace_cell is not None:
                path.append(trace_cell)
                trace_cell = parent_map[trace_cell]
            path.reverse()
            return path

        # Check neighboring cells and add unvisited known-safe cells to the queue.
        for neighbor in get_adjacent_cells(current_cell, grid_size):
            if neighbor in safe_cells and neighbor not in visited_bfs:
                visited_bfs.add(neighbor)
                parent_map[neighbor] = current_cell
                queue.append(neighbor)

    return []


# Move the agent along a planned BFS path and verify no hazard is encountered.
def move_agent(environment, path, path_taken):
    current_position = path[0]
    for next_cell in path[1:]:
        current_position = next_cell
        path_taken.append(current_position)

        if current_position in environment["pit_positions"]:
            return current_position, False, "The agent fell into a pit."
        if current_position == environment["wumpus_position"]:
            return current_position, False, "The agent was killed by the Wumpus."

    return current_position, True, ""


# Run the Wumpus World exploration loop using logical reasoning and BFS.
def run_simulation(gold_position, max_steps=50):
    environment = create_environment(gold_position)
    position = environment["start_position"]
    path_taken = [position]

    knowledge = {
        "visited": set(),
        "safe": {position},
        "no_pit": {position},
        "no_wumpus": {position},
        "possible_pits": set(),
        "possible_wumpus": set(),
    }

    # Main perceive -> reason -> plan (BFS) -> move loop.
    for step_index in range(max_steps):
        percepts = get_percepts(environment, position)
        update_knowledge(knowledge, position, percepts, environment["grid_size"])

        if percepts["glitter"]:
            return {
                "status": "Success",
                "gold_found": True,
                "gold_position": gold_position,
                "path": path_taken,
                "total_steps": len(path_taken) - 1,
                "message": "The agent found and collected the gold safely!",
            }

        # Plan the shortest route through known-safe cells to an unvisited safe cell.
        bfs_path = find_path_bfs(
            position, knowledge["safe"], knowledge["visited"], environment["grid_size"]
        )
        if not bfs_path:
            return {
                "status": "Failure (No Safe Route)",
                "gold_found": False,
                "gold_position": gold_position,
                "path": path_taken,
                "total_steps": len(path_taken) - 1,
                "message": "The agent could not find a safe route to the gold.",
            }

        position, alive, hazard_message = move_agent(environment, bfs_path, path_taken)
        if not alive:
            return {
                "status": "Failure (Hazard)",
                "gold_found": False,
                "gold_position": gold_position,
                "path": path_taken,
                "total_steps": len(path_taken) - 1,
                "message": hazard_message,
            }

    return {
        "status": "Failure (Step Limit)",
        "gold_found": False,
        "gold_position": gold_position,
        "path": path_taken,
        "total_steps": len(path_taken) - 1,
        "message": "The agent reached the maximum step limit without finding the gold.",
    }
