"""Central demonstration program for Uninformed and Informed Search Algorithms."""

import os

from examples.sample_graph import (
    HEURISTIC_VALUES,
    UNWEIGHTED_GRAPH,
    WEIGHTED_GRAPH,
)
from informed_search.a_star_search import a_star_search
from informed_search.best_first_search import greedy_best_first_search
from uninformed_search.bidirectional_search import bidirectional_search
from uninformed_search.breadth_first_search import breadth_first_search
from uninformed_search.depth_first_search import depth_first_search
from uninformed_search.depth_limited_search import depth_limited_search
from uninformed_search.iterative_deepening_search import iterative_deepening_search
from uninformed_search.uniform_cost_search import uniform_cost_search
from wumpus_world.wumpus_world import create_environment, run_simulation


# Clear the terminal screen on Windows, Linux, and macOS.
def clear_screen():
    if os.name == "nt":
        os.system("cls")
    else:
        os.system("clear")


# Print the main selection menu.
def display_menu():
    print("\n========================================")
    print("       AI SEARCH ALGORITHMS")
    print("========================================\n")
    print("UNINFORMED SEARCH")
    print("1. Breadth-First Search (BFS)")
    print("2. Uniform-Cost Search (UCS)")
    print("3. Depth-First Search (DFS)")
    print("4. Depth-Limited Search (DLS)")
    print("5. Iterative Deepening DFS (IDDFS)")
    print("6. Bidirectional Search (BDS)\n")
    print("INFORMED SEARCH")
    print("7. Greedy Best-First Search")
    print("8. A* Search\n")
    print("AI PROBLEM ENVIRONMENT")
    print("9. Wumpus World\n")
    print("0. Exit\n")


# Prompt until the user enters a non-empty node that exists in graph.
def read_valid_node(prompt_text, graph):
    available_nodes = ", ".join(graph.keys())
    while True:
        node_name = input(prompt_text).strip().upper()
        if not node_name:
            print("Error: Node input cannot be empty. Please try again.")
            continue
        if node_name not in graph:
            print(
                f"Error: Node '{node_name}' does not exist in the selected graph. "
                f"Available nodes: {available_nodes}"
            )
            continue
        return node_name


# Collect validated start and goal nodes for the selected graph.
def read_start_and_goal_nodes(graph):
    available_nodes = ", ".join(graph.keys())
    print(f"\nAvailable nodes: {available_nodes}")
    start_node = read_valid_node("Enter the start node: ", graph)
    goal_node = read_valid_node("Enter the goal node: ", graph)
    return start_node, goal_node


# Verify that heuristic_values provides an entry for every node in graph.
def validate_heuristics(graph, heuristic_values):
    missing_nodes = [node for node in graph if node not in heuristic_values]
    if missing_nodes:
        missing_display = ", ".join(missing_nodes)
        print(f"Error: Missing heuristic values for node(s): {missing_display}.")
        return False
    return True


# Read a valid non-negative integer from standard input.
def read_non_negative_integer(prompt_text, default_value=None):
    while True:
        raw_input = input(prompt_text).strip()
        if raw_input == "" and default_value is not None:
            return default_value

        try:
            parsed_value = int(raw_input)
            if parsed_value < 0:
                print("Please enter a non-negative integer (0 or greater).")
                continue
            return parsed_value
        except ValueError:
            print("Invalid input. Please enter a valid integer.")


# Display formatted search results on a clean terminal screen.
def display_result(algorithm_name, start_node, goal_node, result):
    header_title = f"{algorithm_name.upper()} RESULTS"
    print("========================================")
    print(header_title.center(40))
    print("========================================\n")

    print(f"Start Node       : {start_node}")
    print(f"Goal Node        : {goal_node}")

    expanded_display = (
        " -> ".join(result["expanded_nodes"]) if result["expanded_nodes"] else "None"
    )
    print(f"Expanded Nodes   : {expanded_display}")

    if result["status"] == "success":
        path_display = " -> ".join(result["path"])
        print(f"Path             : {path_display}")
        if result["cost"] is not None:
            print(f"Path Cost        : {result['cost']}")
        if "meeting_node" in result and result["meeting_node"] is not None:
            print(f"Meeting Node     : {result['meeting_node']}")
        if "depth_reached" in result:
            print(f"Depth Reached    : {result['depth_reached']}")
        print("Status           : SUCCESS")
    elif result["status"] == "cutoff":
        print("Path             : Not found within depth limit.")
        if "depth_reached" in result:
            print(f"Depth Reached    : {result['depth_reached']}")
        print("Status           : CUTOFF (Depth limit prevented further exploration)")
    else:
        print("Path             : None")
        print("Status           : FAILURE (No path exists to the goal node)")

    print("\n========================================")


# Display a short introduction to Wumpus World before requesting the gold position.
def display_wumpus_intro(start_position, grid_size):
    print("========== WUMPUS WORLD ==========")
    print(
        f"A {grid_size}x{grid_size} cave simulation using Knowledge-Based Reasoning and BFS."
    )
    print(
        f"The agent starts at {start_position} and explores safe cells to find the gold.\n"
    )


# Prompt and validate the gold row and column inside the 4x4 grid.
def read_gold_position():
    environment = create_environment()
    grid_size = environment["grid_size"]
    start_position = environment["start_position"]
    occupied_cells = {environment["wumpus_position"]} | environment["pit_positions"]

    display_wumpus_intro(start_position, grid_size)

    while True:
        raw_row = input(f"Enter gold row (1-{grid_size}): ").strip()
        raw_col = input(f"Enter gold column (1-{grid_size}): ").strip()

        try:
            row = int(raw_row)
            col = int(raw_col)
        except ValueError:
            print("Invalid input. Please enter whole numbers.\n")
            continue

        if not (1 <= row <= grid_size and 1 <= col <= grid_size):
            print(f"Out of bounds. Enter row and column between 1 and {grid_size}.\n")
            continue

        gold_position = (row, col)
        if gold_position == start_position:
            print(f"Gold cannot be placed at the starting cell {start_position}.\n")
            continue
        if gold_position in occupied_cells:
            print("This position is already occupied. Enter another position.\n")
            continue

        return gold_position


# Display the final Wumpus World simulation result on a clean terminal screen.
def display_wumpus_result(result):
    formatted_path = " -> ".join(str(cell) for cell in result["path"])
    print("========== WUMPUS WORLD RESULT ==========\n")
    print(f"Status        : {result['status']}")
    print(f"Gold Found    : {'Yes' if result['gold_found'] else 'No'}")
    print(f"Gold Position : {result['gold_position']}")
    print(f"Path Taken    : {formatted_path}")
    print(f"Total Steps   : {result['total_steps']}")
    print(f"Message       : {result['message']}")
    print("\n=========================================")


# Run the interactive menu loop for demonstrating each search algorithm.
def main():
    while True:
        display_menu()
        try:
            choice = input("Enter your choice: ").strip()

            if choice == "0":
                print("Exiting program. Goodbye!")
                break

            if choice not in {"1", "2", "3", "4", "5", "6", "7", "8", "9"}:
                print("Invalid choice. Please select a number between 0 and 9.")
                continue

            if choice == "9":
                clear_screen()
                gold_position = read_gold_position()
                result = run_simulation(gold_position)
                clear_screen()
                display_wumpus_result(result)
                input("\nPress Enter to return to the main menu...")
                clear_screen()
                continue

            if choice in {"1", "3", "4", "5", "6"}:
                start_node, goal_node = read_start_and_goal_nodes(UNWEIGHTED_GRAPH)
            else:
                start_node, goal_node = read_start_and_goal_nodes(WEIGHTED_GRAPH)

            if choice == "1":
                algorithm_title = "Breadth-First Search"
                result = breadth_first_search(UNWEIGHTED_GRAPH, start_node, goal_node)
            elif choice == "2":
                algorithm_title = "Uniform-Cost Search"
                result = uniform_cost_search(WEIGHTED_GRAPH, start_node, goal_node)
            elif choice == "3":
                algorithm_title = "Depth-First Search"
                result = depth_first_search(UNWEIGHTED_GRAPH, start_node, goal_node)
            elif choice == "4":
                depth_limit = read_non_negative_integer("Enter depth limit (e.g., 2 or 3): ")
                algorithm_title = f"Depth-Limited Search (Limit={depth_limit})"
                result = depth_limited_search(
                    UNWEIGHTED_GRAPH, start_node, goal_node, depth_limit
                )
            elif choice == "5":
                max_depth = read_non_negative_integer(
                    "Enter maximum depth limit (press Enter for default 10): ",
                    default_value=10,
                )
                algorithm_title = f"Iterative Deepening DFS (Max Depth={max_depth})"
                result = iterative_deepening_search(
                    UNWEIGHTED_GRAPH, start_node, goal_node, max_depth=max_depth
                )
            elif choice == "6":
                algorithm_title = "Bidirectional Search"
                result = bidirectional_search(UNWEIGHTED_GRAPH, start_node, goal_node)
            elif choice == "7":
                if not validate_heuristics(WEIGHTED_GRAPH, HEURISTIC_VALUES):
                    continue
                algorithm_title = "Greedy Best-First Search"
                result = greedy_best_first_search(
                    WEIGHTED_GRAPH, start_node, goal_node, HEURISTIC_VALUES
                )
            elif choice == "8":
                if not validate_heuristics(WEIGHTED_GRAPH, HEURISTIC_VALUES):
                    continue
                algorithm_title = "A* Search"
                result = a_star_search(
                    WEIGHTED_GRAPH, start_node, goal_node, HEURISTIC_VALUES
                )

            # Clear menu and input prompts before displaying only the algorithm result.
            clear_screen()
            display_result(algorithm_title, start_node, goal_node, result)

            input("\nPress Enter to return to the main menu...")
            # Clear previous results before showing the main menu again.
            clear_screen()
        except (EOFError, KeyboardInterrupt):
            print("\nExiting program.")
            break


if __name__ == "__main__":
    main()
