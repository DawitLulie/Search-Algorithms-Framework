import heapq


# Find the least-cost path from start_node to goal_node using UCS.
# Parameters:
#   graph (dict): Weighted adjacency list mapping nodes to (neighbor, cost) pairs.
#   start_node: Starting state in the graph.
#   goal_node: Target state to reach.
# Returns:
#   dict: Search result with path, cost, expanded_nodes, and status.
def uniform_cost_search(graph, start_node, goal_node):
    if start_node not in graph or goal_node not in graph:
        return {
            "path": [],
            "cost": None,
            "expanded_nodes": [],
            "status": "failure",
        }

    # Priority queue ordered by cumulative path cost; insertion_order breaks cost ties.
    insertion_order = 0
    frontier = [(0, insertion_order, start_node)]
    best_path_costs = {start_node: 0}
    parent_map = {start_node: None}
    visited_nodes = set()
    expanded_nodes = []

    while frontier:
        current_cost, entry_order, current_node = heapq.heappop(frontier)

        # Skip outdated entries when a cheaper path to current_node was already expanded.
        if current_node in visited_nodes:
            continue

        visited_nodes.add(current_node)
        expanded_nodes.append(current_node)

        # Stop only when the goal is selected for expansion to guarantee optimality.
        if current_node == goal_node:
            solution_path = []
            trace_node = goal_node
            while trace_node is not None:
                solution_path.append(trace_node)
                trace_node = parent_map[trace_node]
            solution_path.reverse()

            return {
                "path": solution_path,
                "cost": current_cost,
                "expanded_nodes": expanded_nodes,
                "status": "success",
            }

        for neighbor_node, edge_cost in graph.get(current_node, []):
            if neighbor_node in visited_nodes:
                continue

            new_path_cost = current_cost + edge_cost
            if (
                neighbor_node not in best_path_costs
                or new_path_cost < best_path_costs[neighbor_node]
            ):
                best_path_costs[neighbor_node] = new_path_cost
                parent_map[neighbor_node] = current_node
                insertion_order += 1
                heapq.heappush(
                    frontier, (new_path_cost, insertion_order, neighbor_node)
                )

    return {
        "path": [],
        "cost": None,
        "expanded_nodes": expanded_nodes,
        "status": "failure",
    }
