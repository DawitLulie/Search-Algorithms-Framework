from collections import deque


# Find the shallowest path from start_node to goal_node using BFS.
# Parameters:
#   graph (dict): Unweighted adjacency list mapping each node to neighbors.
#   start_node: Starting state in the graph.
#   goal_node: Target state to reach.
# Returns:
#   dict: Search result with path, cost, expanded_nodes, and status.
def breadth_first_search(graph, start_node, goal_node):
    if start_node not in graph or goal_node not in graph:
        return {
            "path": [],
            "cost": None,
            "expanded_nodes": [],
            "status": "failure",
        }

    # FIFO queue ensures nodes are explored level by level.
    frontier = deque([start_node])
    # Mark nodes visited upon enqueuing so cyclic graphs do not loop infinitely.
    visited_nodes = {start_node}
    parent_map = {start_node: None}
    expanded_nodes = []

    while frontier:
        current_node = frontier.popleft()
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

        for neighbor_node in graph.get(current_node, []):
            if neighbor_node not in visited_nodes:
                visited_nodes.add(neighbor_node)
                parent_map[neighbor_node] = current_node
                frontier.append(neighbor_node)

    return {
        "path": [],
        "cost": None,
        "expanded_nodes": expanded_nodes,
        "status": "failure",
    }
