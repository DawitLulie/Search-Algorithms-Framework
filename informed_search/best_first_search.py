import heapq


# Find a path from start_node to goal_node using Greedy Best-First Search.
# Uses OPEN and CLOSED lists and expands the node with the lowest h(n).
# Parameters:
#   graph (dict): Weighted adjacency list mapping nodes to (neighbor, cost) pairs.
#   start_node: Starting state in the graph.
#   goal_node: Target state to reach.
#   heuristic_values (dict): Estimated cost h(n) from each node to goal_node.
# Returns:
#   dict: Search result with path, cost, expanded_nodes, and status.
def greedy_best_first_search(graph, start_node, goal_node, heuristic_values):
    if start_node not in graph or goal_node not in graph:
        return {
            "path": [],
            "cost": None,
            "expanded_nodes": [],
            "status": "failure",
        }

    # OPEN list stores (heuristic_cost, insertion_order, node) prioritized by h(n).
    insertion_order = 0
    start_heuristic = heuristic_values.get(start_node, 0)
    open_list = [(start_heuristic, insertion_order, start_node)]
    open_nodes = {start_node}
    closed_list = set()

    parent_map = {start_node: None}
    path_costs = {start_node: 0}
    expanded_nodes = []

    while open_list:
        current_heuristic, entry_order, current_node = heapq.heappop(open_list)
        open_nodes.discard(current_node)
        closed_list.add(current_node)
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
                "cost": path_costs[goal_node],
                "expanded_nodes": expanded_nodes,
                "status": "success",
            }

        for neighbor_node, edge_cost in graph.get(current_node, []):
            # Add successor to OPEN only if it is in neither OPEN nor CLOSED.
            if neighbor_node not in open_nodes and neighbor_node not in closed_list:
                parent_map[neighbor_node] = current_node
                path_costs[neighbor_node] = path_costs[current_node] + edge_cost
                neighbor_heuristic = heuristic_values.get(neighbor_node, 0)
                insertion_order += 1
                open_nodes.add(neighbor_node)
                heapq.heappush(
                    open_list, (neighbor_heuristic, insertion_order, neighbor_node)
                )

    return {
        "path": [],
        "cost": None,
        "expanded_nodes": expanded_nodes,
        "status": "failure",
    }
