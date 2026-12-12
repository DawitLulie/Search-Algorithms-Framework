# Search from start_node to goal_node up to a fixed depth_limit.
# Parameters:
#   graph (dict): Unweighted adjacency list mapping each node to neighbors.
#   start_node: Starting state in the graph.
#   goal_node: Target state to reach.
#   depth_limit (int): Maximum depth allowed from the start node.
# Returns:
#   dict: Search result with path, cost, expanded_nodes, and status
#       ('success', 'cutoff', or 'failure').
def depth_limited_search(graph, start_node, goal_node, depth_limit):
    if start_node not in graph or goal_node not in graph:
        return {
            "path": [],
            "cost": None,
            "expanded_nodes": [],
            "status": "failure",
        }

    if depth_limit < 0:
        return {
            "path": [],
            "cost": None,
            "expanded_nodes": [],
            "status": "cutoff",
        }

    expanded_nodes = []

    # Recursively explore branches until the goal is found or depth_limit is reached.
    def _explore_with_limit(current_node, current_depth, current_path, path_nodes):
        expanded_nodes.append(current_node)

        if current_node == goal_node:
            return "success", list(current_path)

        # Exclude ancestors in the current path to prevent cyclic loops.
        next_neighbors = [
            neighbor_node
            for neighbor_node in graph.get(current_node, [])
            if neighbor_node not in path_nodes
        ]

        # Stop expanding at the depth limit; report cutoff only if deeper nodes exist.
        if current_depth == depth_limit:
            if next_neighbors:
                return "cutoff", []
            return "failure", []

        cutoff_occurred = False
        for neighbor_node in next_neighbors:
            current_path.append(neighbor_node)
            path_nodes.add(neighbor_node)

            branch_status, branch_path = _explore_with_limit(
                neighbor_node,
                current_depth + 1,
                current_path,
                path_nodes,
            )

            if branch_status == "success":
                return "success", branch_path
            if branch_status == "cutoff":
                cutoff_occurred = True

            # Remove the branch node when backtracking so other paths can visit it.
            path_nodes.remove(neighbor_node)
            current_path.pop()

        if cutoff_occurred:
            return "cutoff", []
        return "failure", []

    final_status, solution_path = _explore_with_limit(
        start_node, 0, [start_node], {start_node}
    )

    path_cost = len(solution_path) - 1 if final_status == "success" else None
    return {
        "path": solution_path,
        "cost": path_cost,
        "expanded_nodes": expanded_nodes,
        "status": final_status,
    }
