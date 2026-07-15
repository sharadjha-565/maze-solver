import time
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import matplotlib.animation as animation

# Define a premium, harmonious color palette (Dark Mode)
# Colors:
# 0: Empty/Pathable (Dark Charcoal)
# 1: Wall (Sleek Slate)
# 2: Open Set / Frontier (Soft Yellow/Gold)
# 3: Closed Set / Explored (Teal/Ocean Blue)
# 4: Start (Bright Mint/Emerald)
# 5: Goal (Coral Red)
# 6: Final Path (Vibrant Amber/Gold)
COLOR_PALETTE = [
    '#18191A',  # 0: Empty
    '#3A3B3C',  # 1: Wall
    '#FFE066',  # 2: Open Set (Frontier)
    '#228BE6',  # 3: Closed Set (Explored)
    '#2B8A3E',  # 4: Start (Green)
    '#C92A2A',  # 5: Goal (Red)
    '#FD7E14'   # 6: Final Path (Amber/Gold)
]
CMAP = ListedColormap(COLOR_PALETTE)

def draw_console_maze(maze, path=None, visited=None):
    """
    Renders the maze to the console using rich text symbols.
    """
    print("\n--- Maze Solution (Console View) ---")
    path_set = set(path) if path else set()
    visited_set = set(visited) if visited else set()
    
    # ANSI escape codes for beautiful colors in the terminal
    COLOR_START = '\033[92m'  # Green
    COLOR_GOAL = '\033[91m'   # Red
    COLOR_WALL = '\033[90m'   # Dark Grey
    COLOR_PATH = '\033[93m'   # Gold/Yellow
    COLOR_VISITED = '\033[96m' # Cyan
    COLOR_RESET = '\033[0m'
    
    for r in range(maze.height):
        line = []
        for c in range(maze.width):
            pos = (r, c)
            if pos == maze.start:
                line.append(f"{COLOR_START}S{COLOR_RESET}")
            elif pos == maze.goal:
                line.append(f"{COLOR_GOAL}G{COLOR_RESET}")
            elif maze.grid[r][c]:
                # Solid wall block
                line.append(f"{COLOR_WALL}█{COLOR_RESET}")
            elif pos in path_set:
                # Path marker
                line.append(f"{COLOR_PATH}●{COLOR_RESET}")
            elif pos in visited_set:
                # Visited/Explored marker
                line.append(f"{COLOR_VISITED}·{COLOR_RESET}")
            else:
                # Empty space
                line.append(" ")
        print(" ".join(line))
    print("------------------------------------\n")

def _initialize_plot_data(maze):
    """Helper to initialize the 2D grid matrix for matplotlib."""
    data = np.zeros((maze.height, maze.width), dtype=int)
    
    # Set walls
    for r in range(maze.height):
        for c in range(maze.width):
            if maze.grid[r][c]:
                data[r][c] = 1
                
    # Set start and goal
    data[maze.start[0]][maze.start[1]] = 4
    data[maze.goal[0]][maze.goal[1]] = 5
    return data

def plot_static(maze, path=None, visited=None, title="A* Maze Solver"):
    """
    Plots a static visual representation of the maze, explored nodes, and final path.
    """
    fig, ax = plt.subplots(figsize=(8, 8))
    fig.patch.set_facecolor('#111213')
    ax.set_facecolor('#111213')
    
    data = _initialize_plot_data(maze)
    
    # Overlay visited nodes (except start/goal)
    if visited:
        for r, c in visited:
            if (r, c) != maze.start and (r, c) != maze.goal:
                data[r][c] = 3
                
    # Overlay final path (except start/goal)
    if path:
        for r, c in path:
            if (r, c) != maze.start and (r, c) != maze.goal:
                data[r][c] = 6
                
    im = ax.imshow(data, cmap=CMAP, vmin=0, vmax=6, interpolation='nearest')
    
    # Style grid
    ax.set_xticks(np.arange(-0.5, maze.width, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, maze.height, 1), minor=True)
    ax.grid(which='minor', color='#2A2B2D', linestyle='-', linewidth=1.5)
    
    # Hide major ticks
    ax.set_xticks([])
    ax.set_yticks([])
    
    # Annotate start and goal cells
    ax.text(maze.start[1], maze.start[0], 'S', ha='center', va='center', 
             color='white', fontweight='bold', fontsize=12)
    ax.text(maze.goal[1], maze.goal[0], 'G', ha='center', va='center', 
             color='white', fontweight='bold', fontsize=12)
             
    # Add title and stats
    status_text = "Path Found!" if path else "Goal Unreachable!"
    path_len = len(path) if path else 0
    explored_count = len(visited) if visited else 0
    
    full_title = f"{title}\nStatus: {status_text} | Path Length: {path_len} | Explored Nodes: {explored_count}"
    ax.set_title(full_title, color='white', fontsize=12, pad=15, fontweight='bold')
    
    # Add color legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=COLOR_PALETTE[1], edgecolor='#555', label='Walls'),
        Patch(facecolor=COLOR_PALETTE[3], edgecolor='#555', label='Explored'),
        Patch(facecolor=COLOR_PALETTE[4], edgecolor='#555', label='Start'),
        Patch(facecolor=COLOR_PALETTE[5], edgecolor='#555', label='Goal'),
    ]
    if path:
        legend_elements.append(Patch(facecolor=COLOR_PALETTE[6], edgecolor='#555', label='Shortest Path'))
        
    ax.legend(handles=legend_elements, loc='upper center', bbox_to_anchor=(0.5, -0.05),
              ncol=5, frameon=False, labelcolor='white')
              
    plt.tight_layout()
    plt.show()

def plot_animated(maze, search_results, interval=40, title="A* Maze Solver (Animated)"):
    """
    Animates the A* search progression and path reconstruction step-by-step.
    """
    path = search_results['path']
    visited = search_results['visited']
    open_history = search_results['open_history']
    
    fig, ax = plt.subplots(figsize=(8, 8))
    fig.patch.set_facecolor('#111213')
    ax.set_facecolor('#111213')
    
    # Base grid with walls, start, goal
    base_data = _initialize_plot_data(maze)
    im = ax.imshow(base_data.copy(), cmap=CMAP, vmin=0, vmax=6, interpolation='nearest')
    
    # Style grid
    ax.set_xticks(np.arange(-0.5, maze.width, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, maze.height, 1), minor=True)
    ax.grid(which='minor', color='#2A2B2D', linestyle='-', linewidth=1.5)
    ax.set_xticks([])
    ax.set_yticks([])
    
    # Text overlays for S and G
    start_text = ax.text(maze.start[1], maze.start[0], 'S', ha='center', va='center', 
                         color='white', fontweight='bold', fontsize=12)
    goal_text = ax.text(maze.goal[1], maze.goal[0], 'G', ha='center', va='center', 
                        color='white', fontweight='bold', fontsize=12)

    # Set up legend
    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor=COLOR_PALETTE[1], edgecolor='#555', label='Walls'),
        Patch(facecolor=COLOR_PALETTE[2], edgecolor='#555', label='Frontier (Open)'),
        Patch(facecolor=COLOR_PALETTE[3], edgecolor='#555', label='Explored (Closed)'),
        Patch(facecolor=COLOR_PALETTE[6], edgecolor='#555', label='Shortest Path'),
    ]
    ax.legend(handles=legend_elements, loc='upper center', bbox_to_anchor=(0.5, -0.05),
              ncol=4, frameon=False, labelcolor='white')

    # Total frames = exploration steps + path drawing steps
    exploration_frames = len(visited)
    path_frames = len(path) if path else 0
    total_frames = exploration_frames + path_frames
    
    def update(frame):
        # Create a fresh copy of the base grid map
        grid_state = base_data.copy()
        
        # 1. Search exploration phase
        if frame < exploration_frames:
            # Mark all nodes exploded up to this point as closed
            for idx in range(frame + 1):
                r, c = visited[idx]
                if (r, c) != maze.start and (r, c) != maze.goal:
                    grid_state[r][c] = 3
                    
            # Mark nodes in the current open set (frontier)
            if frame < len(open_history):
                for r, c in open_history[frame]:
                    if (r, c) != maze.start and (r, c) != maze.goal and grid_state[r][c] != 3:
                        grid_state[r][c] = 2
                        
            ax.set_title(f"{title}\nSearching... Step {frame + 1}/{exploration_frames} | Frontier size: {len(open_history[frame]) if frame < len(open_history) else 0}", 
                         color='white', fontsize=12, pad=15, fontweight='bold')
                         
        # 2. Path reconstruction phase
        else:
            # Keep all explored nodes marked as closed
            for r, c in visited:
                if (r, c) != maze.start and (r, c) != maze.goal:
                    grid_state[r][c] = 3
                    
            if path:
                # Animate the path drawing step-by-step
                path_drawn_count = frame - exploration_frames + 1
                for idx in range(min(path_drawn_count, len(path))):
                    r, c = path[idx]
                    if (r, c) != maze.start and (r, c) != maze.goal:
                        grid_state[r][c] = 6
                        
                ax.set_title(f"{title}\nPath Reconstructed! Length: {len(path)} | Total Steps Explored: {exploration_frames}", 
                             color='white', fontsize=12, pad=15, fontweight='bold')
            else:
                ax.set_title(f"{title}\nGoal Unreachable! Total Steps Explored: {exploration_frames}", 
                             color='white', fontsize=12, pad=15, fontweight='bold')
                
        # Re-ensure S and G text labels stay visible above coloring
        start_text.set_zorder(10)
        goal_text.set_zorder(10)
        
        im.set_array(grid_state)
        return [im, start_text, goal_text]

    # Run the animation
    ani = animation.FuncAnimation(fig, update, frames=total_frames, interval=interval, repeat=False, blit=False)
    
    plt.tight_layout()
    plt.show()
