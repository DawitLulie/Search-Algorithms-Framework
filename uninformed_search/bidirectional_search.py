from collections import deque


# Build reverse adjacency list so backward search also works on directed graphs.
def _build_reverse_graph(graph):
    reverse_graph = {node: [] for node in graph}
    for source_node, neighbor_list in graph.items():
        for neighbor_node in neighbor_list:
            if neighbor_node not in reverse_graph:
                reverse_graph[neighbor_node] = []
            reverse_graph[neighbor_node].append(source_node)
    return reverse_graph


# Combine forward and backward parent chains at meeting_node.
def _reconstruct_bidirectional_path(forward_parents, backward_parents, meeting_node):
    forward_path = []
    trace_node = meeting_node
    while trace_node is not None:
        forward_path.append(trace_node)
        trace_node = forward_parents[trace_node]
    forward_path.reverse()

    backward_path = []
    trace_node = backward_parents[meeting_node]
    while trace_node is not None:
        backward_path.append(trace_node)
        trace_node = backward_parents[trace_node]

    return forward_path + backward_path


# Search simultaneously forward from start_node and backward from goal_node.
# Parameters:
#   graph (dict): Unweighted adjacency list mapping each node to neighbors.
#   start_node: Starting state in the graph.
#   goal_node: Target state to reach.
# Returns:
#   dict: Search result with path, cost, expanded_nodes, status, and meeting_node.
def bidirectional_search(graph, start_node, goal_node):
    if start_node not in graph or goal_node not in graph:
        return {
            "path": [],
            "cost": None,
            "expanded_nodes": [],
            "status": "failure",
            "meeting_node": None,
        }

    if start_node == goal_node:
        return {
            "path": [start_node],
            "cost": 0,
            "expanded_nodes": [start_node],
            "status": "success",
            "meeting_node": start_node,
        }

    reverse_graph = _build_reverse_graph(graph)

    forward_queue = deque([start_node])
    backward_queue = deque([goal_node])
    forward_parents = {start_node: None}
    backward_parents = {goal_node: None}
    expanded_nodes = []

    while forward_queue and backward_queue:
        # Expand one full level from the forward frontier.
        forward_level_count = len(forward_queue)
        for step_index in range(forward_level_count):
            current_forward_node = forward_queue.popleft()
            expanded_nodes.append(current_forward_node)

            for neighbor_node in graph.get(current_forward_node, []):
                if neighbor_node not in forward_parents:
                    forward_parents[neighbor_node] = current_forward_node
                    forward_queue.append(neighbor_node)

                    if neighbor_node in backward_parents:
                        solution_path = _reconstruct_bidirectional_path(
                            forward_parents, backward_parents, neighbor_node
                        )
                        return {
                            "path": solution_path,
                            "cost": len(solution_path) - 1,
                            "expanded_nodes": expanded_nodes,
                            "status": "success",
                            "meeting_node": neighbor_node,
                        }

        # Expand one full level from the backward frontier.
        backward_level_count = len(backward_queue)
        for step_index in range(backward_level_count):
            current_backward_node = backward_queue.popleft()
            expanded_nodes.append(current_backward_node)

            for neighbor_node in reverse_graph.get(current_backward_node, []):
                if neighbor_node not in backward_parents:
                    backward_parents[neighbor_node] = current_backward_node
                    backward_queue.append(neighbor_node)

                    if neighbor_node in forward_parents:
                        solution_path = _reconstruct_bidirectional_path(
                            forward_parents, backward_parents, neighbor_node
                        )
                        return {
                            "path": solution_path,
                            "cost": len(solution_path) - 1,
                            "expanded_nodes": expanded_nodes,
                            "status": "success",
                            "meeting_node": neighbor_node,
                        }

    return {
        "path": [],
        "cost": None,
        "expanded_nodes": expanded_nodes,
        "status": "failure",
        "meeting_node": None,
    }
