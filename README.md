# AI Search Algorithms

Python implementations of eight classical Artificial Intelligence search algorithms—six uninformed (blind) search strategies and two informed (heuristic) search strategies—paired with an interactive CLI runner and sample graphs.

## Overview

This project demonstrates how different search strategies explore a state-space graph to find a path from a user-selected start node to a goal node. Each algorithm is implemented independently in its own module with consistent return structures (`path`, `cost`, `expanded_nodes`, and `status`), making it easy to compare exploration orders, path lengths, path costs, and cutoff or failure behavior side by side.
 
## Implemented Algorithms

### Uninformed (Blind) Search

| Algorithm | Module & Function | Strategy & Data Structure | Key Characteristic |
| :--- | :--- | :--- | :--- |
| **Breadth-First Search (BFS)** | [`breadth_first_search.py`](uninformed_search/breadth_first_search.py) (`breadth_first_search`) | Level-by-level traversal using a FIFO queue (`collections.deque`) | Guarantees the shallowest solution (fewest edges) in an unweighted graph |
| **Uniform-Cost Search (UCS)** | [`uniform_cost_search.py`](uninformed_search/uniform_cost_search.py) (`uniform_cost_search`) | Expands the lowest cumulative path cost `g(n)` using a min-heap (`heapq`) | Guarantees the least-cost path on weighted graphs; stops only when the goal is popped for expansion |
| **Depth-First Search (DFS)** | [`depth_first_search.py`](uninformed_search/depth_first_search.py) (`depth_first_search`) | Explores deep branches before backtracking using a LIFO stack (`list`) | Low memory usage; not guaranteed to find the shortest or optimal path |
| **Depth-Limited Search (DLS)** | [`depth_limited_search.py`](uninformed_search/depth_limited_search.py) (`depth_limited_search`) | Recursive DFS bounded by a fixed `depth_limit` | Prevents infinite deep paths and distinguishes `success`, `cutoff`, and `failure` |
| **Iterative Deepening DFS (IDDFS)** | [`iterative_deepening_search.py`](uninformed_search/iterative_deepening_search.py) (`iterative_deepening_search`) | Repeated depth-limited passes with depth limits increasing from `0` to `max_depth` | Combines DFS memory efficiency with BFS shallowest-path completeness |
| **Bidirectional Search (BDS)** | [`bidirectional_search.py`](uninformed_search/bidirectional_search.py) (`bidirectional_search`) | Simultaneous level-by-level BFS forward from start and backward from goal (`collections.deque`) | Stops where the two frontiers intersect (`meeting_node`) and reconstructs the combined path |

### Informed (Heuristic) Search

| Algorithm | Module & Function | Strategy & Evaluation Criterion | Key Characteristic |
| :--- | :--- | :--- | :--- |
| **Greedy Best-First Search (GBFS)** | [`best_first_search.py`](informed_search/best_first_search.py) (`greedy_best_first_search`) | Uses `OPEN` (`heapq` + `set`) and `CLOSED` (`set`) lists ordered by `h(n)` | Quickly prioritizes nodes estimated to be closest to the goal; not guaranteed to be cost-optimal |
| **A\* Search (A\*)** | [`a_star_search.py`](informed_search/a_star_search.py) (`a_star_search`) | Uses `OPEN` (`heapq` + `set`) and `CLOSED` (`set`) lists ordered by `f(n) = g(n) + h(n)` | Balances path cost so far `g(n)` and heuristic `h(n)`; updates parent pointers when a cheaper path is found |

## Project Structure

```text
AI_Search_Algorithms/
├── uninformed_search/
│   ├── __init__.py
│   ├── breadth_first_search.py
│   ├── uniform_cost_search.py
│   ├── depth_first_search.py
│   ├── depth_limited_search.py
│   ├── iterative_deepening_search.py
│   └── bidirectional_search.py
├── informed_search/
│   ├── __init__.py
│   ├── best_first_search.py
│   └── a_star_search.py
├── examples/
│   ├── __init__.py
│   ├── sample_graph.py
│   └── main.py
└── README.md
```

## Technologies and Python Libraries Used

This project uses Python 3 and relies exclusively on the Python Standard Library (no external third-party dependencies):

- `collections.deque` — FIFO queues in BFS and Bidirectional Search
- `heapq` — Min-heap priority queues in UCS, Greedy Best-First Search, and A\* Search
- `os` — Cross-platform terminal clearing (`cls` / `clear`) in `examples/main.py`

## Requirements and Setup

- **Python**: Python 3.6 or newer (uses f-strings and standard library modules only).
- **Dependencies**: None. No `pip install` step is required.

1. **Clone the repository** (replace `<repository-url>` with your repository URL) and enter the project root directory:

```bash
git clone <repository-url>
cd AI_Search_Algorithms
```

2. **Create a virtual environment** (optional, recommended for isolation):

```bash
python -m venv .venv
```

3. **Activate the virtual environment**:

- **Windows (PowerShell)**:

```powershell
.venv\Scripts\Activate.ps1
```

- **Windows (Command Prompt)**:

```cmd
.venv\Scripts\activate.bat
```

- **Linux / macOS**:

```bash
source .venv/bin/activate
```

## How to Run

From the `AI_Search_Algorithms/` root directory, run:

```bash
python -m examples.main
```

You can also import and call any algorithm directly from Python:

```python
from examples.sample_graph import WEIGHTED_GRAPH, HEURISTIC_VALUES
from informed_search import a_star_search

result = a_star_search(WEIGHTED_GRAPH, "S", "G", HEURISTIC_VALUES)
print(result)
# Returns a dictionary with keys: 'path', 'cost', 'expanded_nodes', and 'status'
```

## Interactive Menu Usage

1. Run `python -m examples.main` to display the menu (`1`–`6` for Uninformed Search, `7`–`8` for Informed Search, `0` to exit).
2. Enter your choice (`1`–`8`). Invalid menu inputs display an error message and re-prompt without clearing the screen.
3. Enter the **start node** and **goal node** when prompted:
   - Input is trimmed and converted to uppercase (for example, `s` is treated as `S`).
   - Empty inputs or node names not present in the selected graph are rejected with a list of valid nodes.
   - Entering the same node for both start and goal is allowed and immediately returns a one-node path with cost `0`.
4. Provide additional parameters if prompted:
   - **Option 4 (DLS)**: Enter a non-negative integer for `depth_limit`.
   - **Option 5 (IDDFS)**: Enter a non-negative integer for `max_depth`, or press `Enter` to use the default (`10`).
5. After inputs are validated, the terminal screen clears and displays only the current algorithm's results. Press `Enter` to clear the screen and return to the main menu.

## Graph Configurations and Inputs

Sample data is defined in [`examples/sample_graph.py`](examples/sample_graph.py) and contains the nodes `S`, `A`, `B`, `C`, `D`, `E`, `F`, and `G`:

- **`UNWEIGHTED_GRAPH`** (`dict[str, list[str]]`): Used by BFS, DFS, DLS, IDDFS, and Bidirectional Search. Includes cycles (`S–A–C–D–E–B–S`) and a dead-end branch (`C–F`) to demonstrate cycle handling and backtracking.
- **`WEIGHTED_GRAPH`** (`dict[str, list[tuple[str, int]]]`): Used by UCS, Greedy Best-First Search, and A\* Search. Each node maps to `(neighbor_node, edge_cost)` pairs with non-uniform edge weights.
- **`HEURISTIC_VALUES`** (`dict[str, int]`): Heuristic estimates `h(n)` to goal node `G`:
  `{"S": 7, "A": 5, "B": 1, "C": 4, "D": 3, "E": 1, "F": 6, "G": 0}`.

## Understanding the Displayed Results

| Output Field | Description |
| :--- | :--- |
| **Start Node / Goal Node** | The validated start and target nodes entered by the user |
| **Expanded Nodes** | Nodes in the exact order they were popped/expanded during the search |
| **Path** | Discovered sequence of nodes from start to goal (or a not-found message on cutoff/failure) |
| **Path Cost** | Number of edges for unweighted algorithms; sum of edge weights for weighted algorithms |
| **Meeting Node** | Displayed for Bidirectional Search when forward and backward searches meet |
| **Depth Reached** | Displayed for IDDFS to show the depth iteration where the search stopped |
| **Status** | `SUCCESS`, `CUTOFF` (depth limit stopped deeper exploration), or `FAILURE` (no path found) |

## Important Implementation Notes

- **Independent modules**: Each of the eight algorithm files has no dependencies on the other algorithm files and uses only Python standard library modules.
- **Cycle prevention**:
  - BFS, UCS, DFS, Greedy Best-First Search, and Bidirectional Search track visited/closed states.
  - DLS and IDDFS track ancestors along the active path (`path_nodes`) so cyclic edges are skipped without blocking alternative branches.
- **Goal-expansion optimality check**: UCS and A\* terminate only when `goal_node` is popped from the priority queue (`frontier` / `open_list`) for expansion, not when it is first generated as a neighbor.
- **A\* path relaxation**: If a lower-cost `g(n)` path to a node already in `OPEN` or `CLOSED` is discovered, A\* updates its cost and parent pointer (and reopens it if it was in `CLOSED`).
- **Directed & undirected support in BDS**: `bidirectional_search` constructs a reverse adjacency list (`_build_reverse_graph`) so backward expansion works on both undirected and directed unweighted graphs.

## Limitations and Notes

- **Goal-specific heuristics in `sample_graph.py`**: `HEURISTIC_VALUES` is estimated relative to goal node `G` (`HEURISTIC_VALUES["G"] == 0`). When selecting a different goal node for Greedy Best-First Search or A\* Search, all nodes still have valid numeric heuristic entries so the program runs without error, but A\* optimality is only guaranteed when `h(n)` is admissible for the chosen goal.
- **Static sample graph**: The interactive CLI uses the graph definitions in `examples/sample_graph.py`. To test custom graphs without editing `examples/sample_graph.py`, import the algorithm functions directly in Python.
- **Terminal clearing behavior**: `clear_screen()` runs `os.system("cls")` on Windows and `os.system("clear")` on POSIX systems; inside redirected streams or some IDE consoles, screen clearing may have no visual effect.
