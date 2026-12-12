import heapq


# Find an optimal path from start_node to goal_node using A* Search.
# Uses OPEN and CLOSED lists with evaluation function f(n) = g(n) + h(n).
# Parameters:
#   graph (dict): Weighted adjacency list mapping nodes to (neighbor, cost) pairs.
#   start_node: Starting state in the graph.
#   goal_node: Target state to reach.
#   heuristic_values (dict): Estimated cost h(n) from each node to goal_node.
# Returns:
#   dict: Search result with path, cost, expanded_nodes, and status.
def a_star_search(graph, start_node, goal_node, heuristic_values):
    if start_node not in graph or goal_node not in graph:
        return {
            "path": [],
            "cost": None,
            "expanded_nodes": [],
            "status": "failure",
        }

    # OPEN list stores (evaluation_cost, insertion_order, node) ordered by f(n) = g(n) + h(n).
    insertion_order = 0
    start_evaluation_cost = heuristic_values.get(start_node, 0)
    open_list = [(start_evaluation_cost, insertion_order, start_node)]
    open_nodes = {start_node}
    closed_list = set()

    actual_costs = {start_node: 0}
    parent_map = {start_node: None}
    expanded_nodes = []

    while open_list:
        evaluation_cost, entry_order, current_node = heapq.heappop(open_list)

        # Ignore stale heap entries superseded by a lower-cost path.
        if current_node not in open_nodes:
            continue

        open_nodes.remove(current_node)
        closed_list.add(current_node)
        expanded_nodes.append(current_node)

        # Terminate only when the goal node is selected for expansion from OPEN.
        if current_node == goal_node:
            solution_path = []
            trace_node = goal_node
            while trace_node is not None:
                solution_path.append(trace_node)
                trace_node = parent_map[trace_node]
            solution_path.reverse()

            return {
                "path": solution_path,
                "cost": actual_costs[goal_node],
                "expanded_nodes": expanded_nodes,
                "status": "success",
            }

        for neighbor_node, edge_cost in graph.get(current_node, []):
            new_actual_cost = actual_costs[current_node] + edge_cost

            if neighbor_node not in open_nodes and neighbor_node not in closed_list:
                actual_costs[neighbor_node] = new_actual_cost
                parent_map[neighbor_node] = current_node
                neighbor_evaluation_cost = (
                    new_actual_cost + heuristic_values.get(neighbor_node, 0)
                )
                insertion_order += 1
                open_nodes.add(neighbor_node)
                heapq.heappush(
                    open_list, (neighbor_evaluation_cost, insertion_order, neighbor_node)
                )
            elif new_actual_cost < actual_costs[neighbor_node]:
                # Update back pointer and cost when a cheaper path to neighbor_node is found.
                actual_costs[neighbor_node] = new_actual_cost
                parent_map[neighbor_node] = current_node
                neighbor_evaluation_cost = (
                    new_actual_cost + heuristic_values.get(neighbor_node, 0)
                )

                if neighbor_node in closed_list:
                    closed_list.remove(neighbor_node)

                open_nodes.add(neighbor_node)
                insertion_order += 1
                heapq.heappush(
                    open_list, (neighbor_evaluation_cost, insertion_order, neighbor_node)
                )

    return {
        "path": [],
        "cost": None,
        "expanded_nodes": expanded_nodes,
        "status": "failure",
    }
