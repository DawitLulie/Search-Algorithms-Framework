# Run one depth-limited pass for iterative deepening search.
def _run_depth_limited_pass(
    graph, current_node, goal_node, current_depth, depth_limit, current_path, path_nodes, expanded_nodes
):
    expanded_nodes.append(current_node)

    if current_node == goal_node:
        return "success", list(current_path)

    next_neighbors = [
        neighbor_node
        for neighbor_node in graph.get(current_node, [])
        if neighbor_node not in path_nodes
    ]

    if current_depth == depth_limit:
        if next_neighbors:
            return "cutoff", []
        return "failure", []

    cutoff_occurred = False
    for neighbor_node in next_neighbors:
        current_path.append(neighbor_node)
        path_nodes.add(neighbor_node)

        branch_status, branch_path = _run_depth_limited_pass(
            graph,
            neighbor_node,
            goal_node,
            current_depth + 1,
            depth_limit,
            current_path,
            path_nodes,
            expanded_nodes,
        )

        if branch_status == "success":
            return "success", branch_path
        if branch_status == "cutoff":
            cutoff_occurred = True

        path_nodes.remove(neighbor_node)
        current_path.pop()

    if cutoff_occurred:
        return "cutoff", []
    return "failure", []


# Find a shallowest path by repeating depth-limited search with increasing limits.
# Parameters:
#   graph (dict): Unweighted adjacency list mapping each node to neighbors.
#   start_node: Starting state in the graph.
#   goal_node: Target state to reach.
#   max_depth (int): Maximum depth limit to try before stopping.
# Returns:
#   dict: Search result with path, cost, expanded_nodes, status, and depth_reached.
def iterative_deepening_search(graph, start_node, goal_node, max_depth=10):
    if start_node not in graph or goal_node not in graph:
        return {
            "path": [],
            "cost": None,
            "expanded_nodes": [],
            "status": "failure",
            "depth_reached": 0,
        }

    if max_depth < 0:
        return {
            "path": [],
            "cost": None,
            "expanded_nodes": [],
            "status": "cutoff",
            "depth_reached": 0,
        }

    expanded_nodes = []

    for current_limit in range(max_depth + 1):
        pass_status, solution_path = _run_depth_limited_pass(
            graph,
            start_node,
            goal_node,
            0,
            current_limit,
            [start_node],
            {start_node},
            expanded_nodes,
        )

        if pass_status == "success":
            return {
                "path": solution_path,
                "cost": len(solution_path) - 1,
                "expanded_nodes": expanded_nodes,
                "status": "success",
                "depth_reached": current_limit,
            }

        # Stop immediately if the entire reachable space has no solution.
        if pass_status == "failure":
            return {
                "path": [],
                "cost": None,
                "expanded_nodes": expanded_nodes,
                "status": "failure",
                "depth_reached": current_limit,
            }

    return {
        "path": [],
        "cost": None,
        "expanded_nodes": expanded_nodes,
        "status": "cutoff",
        "depth_reached": max_depth,
    }
