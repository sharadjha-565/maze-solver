import time
import sys
from maze import Maze
from heuristics import manhattan_distance, euclidean_distance
from astar import a_star_search
from visualizer import draw_console_maze, plot_static, plot_animated

# Preset Mazes
DEFAULT_MAZE = """
S . # . . . . . . .
. . # . # # # # . .
. . # . # . . # . .
. . . . # . . # . .
# # # . # . . # . .
. . . . # . . # . .
. # # # # . . # . .
. . . . . . . # . .
# # # # # # . # . .
. . . . . . . . . G
"""

UNREACHABLE_MAZE = """
S . . # . . . . . .
. . . # . . . . . .
. . . # . . . . . .
# # # # . . . . . .
. . . . . . . . . .
. . . . . . # # # #
. . . . . . # . . #
. . . . . . # . G #
. . . . . . # # # #
. . . . . . . . . .
"""

def print_header(title):
    print("\n" + "=" * 50)
    print(f" {title.center(48)} ")
    print("=" * 50)

def get_choice(prompt, options, default=1):
    while True:
        try:
            print(prompt)
            for idx, opt in enumerate(options, 1):
                print(f"  [{idx}] {opt}")
            val = input(f"Choice (default={default}): ").strip()
            if not val:
                return default
            choice = int(val)
            if 1 <= choice <= len(options):
                return choice
            print(f"Error: Please choose a number between 1 and {len(options)}.")
        except ValueError:
            print("Error: Invalid number format. Please enter an integer.")

def main():
    print_header("A* Maze Pathfinding Solver")
    print("Welcome! Let's configure your maze solver.")

    # 1. Choose Maze Layout
    maze_options = [
        "Default Maze (10x10 with Obstacles)",
        "Unreachable Maze (Goal blocked)",
        "Generate Random Maze",
    ]
    maze_choice = get_choice("Choose a maze layout:", maze_options, 1)

    maze = None
    if maze_choice == 1:
        maze = Maze.from_text(DEFAULT_MAZE)
        print("\nLoaded Default Maze.")
    elif maze_choice == 2:
        maze = Maze.from_text(UNREACHABLE_MAZE)
        print("\nLoaded Unreachable Maze.")
    else:
        print("\n--- Random Grid Configuration ---")
        try:
            height = int(input("Enter grid height (default=15): ").strip() or "15")
            width = int(input("Enter grid width (default=15): ").strip() or "15")
            density_str = input("Enter wall density (0.0 - 0.5, default=0.25): ").strip()
            density = float(density_str) if density_str else 0.25
            if not (0.0 <= density <= 0.6):
                print("Invalid density. Defaulting to 0.25.")
                density = 0.25
        except ValueError:
            print("Invalid inputs. Defaulting to 15x15 with 0.25 density.")
            height, width, density = 15, 15, 0.25
            
        maze = Maze.generate_random(height, width, wall_density=density)
        print(f"\nGenerated random {height}x{width} maze with wall density {density:.2f}.")

    # 2. Choose Movement Rule
    movement_options = [
        "Orthogonal Only (4 directions: Up, Down, Left, Right)",
        "Allow Diagonal Movement (8 directions)",
    ]
    movement_choice = get_choice("\nChoose movement rule:", movement_options, 1)
    allow_diagonal = (movement_choice == 2)

    # 3. Choose Heuristic
    heuristic_options = [
        "Manhattan Distance (best for 4-directional)",
        "Euclidean Distance (best for 8-directional or straight line)",
    ]
    heuristic_choice = get_choice("\nChoose heuristic function:", heuristic_options, 1)
    heuristic = manhattan_distance if heuristic_choice == 1 else euclidean_distance

    # 4. Run Search and Time It
    print("\nExecuting A* Search...")
    start_time = time.perf_counter()
    results = a_star_search(maze, heuristic_func=heuristic, allow_diagonal=allow_diagonal)
    elapsed_time = (time.perf_counter() - start_time) * 1000  # in ms

    path = results['path']
    visited = results['visited']
    
    print("\n--- Search Results Summary ---")
    if path:
        print(f"Status: SUCCESS (Path found!)")
        print(f"Path Length: {len(path)} steps")
        # Step cost details
        total_cost = results['g_scores'][maze.goal]
        print(f"Total Movement Cost: {total_cost:.3f}")
    else:
        print(f"Status: FAILED (Goal is unreachable from Start)")
        
    print(f"Nodes Explored: {len(visited)}")
    print(f"Execution Time: {elapsed_time:.3f} ms")

    # 5. Choose Visualization
    visual_options = [
        "Console (Print ASCII map with colored path/walls)",
        "Matplotlib Static Plot",
        "Matplotlib Search Animation (Step-by-step)",
        "All of the above"
    ]
    visual_choice = get_choice("\nChoose visualization format:", visual_options, 3)

    if visual_choice in (1, 4):
        draw_console_maze(maze, path=path, visited=visited)
        
    if visual_choice in (2, 4):
        plot_static(maze, path=path, visited=visited, 
                    title=f"A* Pathfinding ({'8-Dir' if allow_diagonal else '4-Dir'}, {'Manhattan' if heuristic_choice == 1 else 'Euclidean'})")
                    
    if visual_choice in (3, 4):
        # We pass the search_results dictionary to the animation visualizer
        title_str = f"A* Animation ({'8-Dir' if allow_diagonal else '4-Dir'}, {'Manhattan' if heuristic_choice == 1 else 'Euclidean'})"
        plot_animated(maze, results, interval=50, title=title_str)

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting program. Goodbye!")
        sys.exit(0)
