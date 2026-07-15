import heapq
from node import Node
from heuristics import manhattan_distance

def a_star_search(maze, heuristic_func=manhattan_distance, allow_diagonal=False):
    """
    Executes the A* pathfinding algorithm on the given Maze.
    
    :param maze: Maze instance
    :param heuristic_func: Function (pos1, pos2) -> float representing heuristic cost
    :param allow_diagonal: If True, search allows diagonal steps
    :return: A dictionary containing:
        - 'path': List of (row, col) coordinates from start to goal, or None if unreachable
        - 'visited': List of (row, col) coordinates in the order they were popped/expanded
        - 'closed_set': Set of all expanded (row, col) coordinates
        - 'g_scores': Dict mapping (row, col) -> float representing final g-scores
        - 'open_history': List of lists of (row, col) representing the open list at each step
    """
    start_pos = maze.start
    goal_pos = maze.goal

    # Priority queue storing Nodes
    open_list = []
    
    # Hash set to quickly check what's in the open list by position
    open_set_positions = set()
    
    # Set of coordinates that have been popped (expanded)
    closed_set = set()
    
    # History tracking for visualization
    visited_order = []
    open_history = []

    # Initialize start node
    start_node = Node(start_pos)
    start_node.g = 0.0
    start_node.h = heuristic_func(start_pos, goal_pos)
    start_node.f = start_node.g + start_node.h

    heapq.heappush(open_list, start_node)
    open_set_positions.add(start_pos)

    # Track best g-scores
    g_scores = {start_pos: 0.0}

    # Counter to break priority queue ties in case f and h are identical
    # Although Node handles this, we can also use unique IDs or insertion order.
    # Our Node class breaks ties by h-score, which is sufficient and elegant.

    path = None

    while open_list:
        # Record open list state for visualization history
        # We store just the coordinates of nodes currently in the queue
        open_history.append(list(open_set_positions))

        # Pop node with lowest f-score
        current_node = heapq.heappop(open_list)
        current_pos = current_node.position
        
        # Remove from open positions tracker
        if current_pos in open_set_positions:
            open_set_positions.remove(current_pos)

        # Skip if we already expanded this position (might happen due to duplicates pushed in heap)
        if current_pos in closed_set:
            continue

        # Add to closed set and visited history
        closed_set.add(current_pos)
        visited_order.append(current_pos)

        # Check if goal reached
        if current_pos == goal_pos:
            # Reconstruct path
            path = []
            curr = current_node
            while curr is not None:
                path.append(curr.position)
                curr = curr.parent
            path.reverse()  # Start to goal
            break

        # Process all valid neighbors
        for neighbor_pos, step_cost in maze.get_neighbors(current_pos[0], current_pos[1], allow_diagonal):
            if neighbor_pos in closed_set:
                continue

            tentative_g = g_scores[current_pos] + step_cost

            # If this path to neighbor is better than any previous one, or it's new
            if neighbor_pos not in g_scores or tentative_g < g_scores[neighbor_pos]:
                g_scores[neighbor_pos] = tentative_g
                
                neighbor_node = Node(neighbor_pos, parent=current_node)
                neighbor_node.g = tentative_g
                neighbor_node.h = heuristic_func(neighbor_pos, goal_pos)
                neighbor_node.f = tentative_g + neighbor_node.h

                heapq.heappush(open_list, neighbor_node)
                open_set_positions.add(neighbor_pos)

    return {
        'path': path,
        'visited': visited_order,
        'closed_set': closed_set,
        'g_scores': g_scores,
        'open_history': open_history
    }
