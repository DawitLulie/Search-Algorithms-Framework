# Search from start_node to goal_node by exploring deep paths before backtracking.
# Parameters:
#   graph (dict): Unweighted adjacency list mapping each node to neighbors.
#   start_node: Starting state in the graph.
#   goal_node: Target state to reach.
# Returns:
#   dict: Search result with path, cost, expanded_nodes, and status.
def depth_first_search(graph, start_node, goal_node):
    if start_node not in graph or goal_node not in graph:
        return {
            "path": [],
            "cost": None,
            "expanded_nodes": [],
            "status": "failure",
        }

    # LIFO stack stores (node, parent_node) pairs so backtracking keeps exact parents.
    frontier_stack = [(start_node, None)]
    visited_nodes = set()
    parent_map = {}
    expanded_nodes = []

    while frontier_stack:
        current_node, parent_node = frontier_stack.pop()

        # Skip nodes already expanded via an earlier branch to avoid cycles.
        if current_node in visited_nodes:
            continue

        visited_nodes.add(current_node)
        parent_map[current_node] = parent_node
        expanded_nodes.append(current_node)

        if current_node == goal_node:
            solution_path = []
            trace_node = goal_node
            while trace_node is not None:
                solution_path.append(trace_node)
                trace_node = parent_map[trace_node]
            solution_path.reverse()

            return {
                "path": solution_path,
                "cost": len(solution_path) - 1,
                "expanded_nodes": expanded_nodes,
                "status": "success",
            }

        # Push neighbors in reverse order so the leftmost neighbor is popped first.
        for neighbor_node in reversed(graph.get(current_node, [])):
            if neighbor_node not in visited_nodes:
                frontier_stack.append((neighbor_node, current_node))

    return {
        "path": [],
        "cost": None,
        "expanded_nodes": expanded_nodes,
        "status": "failure",
    }
