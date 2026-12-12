"""Sample graphs and heuristic values for demonstrating search algorithms."""

START_NODE = "S"
GOAL_NODE = "G"

# Unweighted adjacency-list graph used by BFS, DFS, DLS, IDDFS, and Bidirectional Search.
UNWEIGHTED_GRAPH = {
    "S": ["A", "B"],
    "A": ["S", "C", "D"],
    "B": ["S", "E"],
    "C": ["A", "F", "D"],
    "D": ["A", "C", "E", "G"],
    "E": ["B", "D", "G"],
    "F": ["C"],
    "G": ["D", "E"],
}

# Weighted adjacency-list graph used by UCS, Greedy Best-First Search, and A*.
# Each entry maps a node to a list of (neighbor_node, edge_cost) tuples.
WEIGHTED_GRAPH = {
    "S": [("A", 2), ("B", 7)],
    "A": [("S", 2), ("C", 2), ("D", 5)],
    "B": [("S", 7), ("E", 1)],
    "C": [("A", 2), ("F", 3), ("D", 1)],
    "D": [("A", 5), ("C", 1), ("E", 2), ("G", 4)],
    "E": [("B", 1), ("D", 2), ("G", 1)],
    "F": [("C", 3)],
    "G": [("D", 4), ("E", 1)],
}

# Admissible and consistent heuristic estimates h(n) from each node to GOAL_NODE ('G').
HEURISTIC_VALUES = {
    "S": 7,
    "A": 5,
    "B": 1,
    "C": 4,
    "D": 3,
    "E": 1,
    "F": 6,
    "G": 0,
}
