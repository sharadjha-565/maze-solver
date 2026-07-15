import random

class Maze:
    """
    Represents the maze grid environment.
    Grid cells are indexed in row-major order: (row, col) or (r, c).
    A cell value of True indicates a wall; False indicates an open space.
    """
    def __init__(self, height, width, grid=None, start=None, goal=None):
        self.height = height
        self.width = width
        
        # Initialize grid (all open spaces if not provided)
        if grid is not None:
            self.grid = grid
        else:
            self.grid = [[False for _ in range(width)] for _ in range(height)]
            
        self.start = start if start is not None else (0, 0)
        self.goal = goal if goal is not None else (height - 1, width - 1)

    def is_in_bounds(self, row, col):
        """Checks if a cell coordinate is within the grid boundaries."""
        return 0 <= row < self.height and 0 <= col < self.width

    def is_wall(self, row, col):
        """Checks if a cell contains a wall."""
        if not self.is_in_bounds(row, col):
            return True
        return self.grid[row][col]

    def is_valid(self, row, col):
        """Checks if a cell is inside boundaries and is not a wall."""
        return self.is_in_bounds(row, col) and not self.is_wall(row, col)

    def get_neighbors(self, row, col, allow_diagonal=False):
        """
        Retrieves the valid neighbors of a cell along with the step cost to reach them.
        
        - Orthogonal step cost: 1.0
        - Diagonal step cost: sqrt(2) ≈ 1.414
        
        :param row: Row index of cell
        :param col: Column index of cell
        :param allow_diagonal: If True, returns diagonal neighbors as well
        :return: List of tuples ((neighbor_row, neighbor_col), step_cost)
        """
        neighbors = []
        
        # 1. Orthogonal directions: Up, Down, Left, Right
        orthogonal_directions = [
            (-1, 0),  # Up
            (1, 0),   # Down
            (0, -1),  # Left
            (0, 1)    # Right
        ]
        for dr, dc in orthogonal_directions:
            nr, nc = row + dr, col + dc
            if self.is_valid(nr, nc):
                neighbors.append(((nr, nc), 1.0))
                
        # 2. Diagonal directions: Up-Left, Up-Right, Down-Left, Down-Right
        if allow_diagonal:
            diagonal_directions = [
                (-1, -1),  # Up-Left
                (-1, 1),   # Up-Right
                (1, -1),   # Down-Left
                (1, 1)     # Down-Right
            ]
            for dr, dc in diagonal_directions:
                nr, nc = row + dr, col + dc
                if self.is_valid(nr, nc):
                    # Optional rule for pathfinding: prevent "corner cutting"
                    # A diagonal step is only allowed if at least one of the shared orthogonal sides is open
                    # For example, if moving Up-Right, we check Up and Right cells.
                    # If BOTH are walls, we cannot squeeze diagonally through them.
                    orthogonal_1 = (row + dr, col)
                    orthogonal_2 = (row, col + dc)
                    
                    if not (self.is_wall(*orthogonal_1) and self.is_wall(*orthogonal_2)):
                        # Cost of diagonal move is sqrt(2)
                        neighbors.append(((nr, nc), 1.41421356237))
                        
        return neighbors

    @classmethod
    def from_text(cls, text_map):
        """
        Parses a maze from a multiline string.
        Supports both space-separated cells (e.g., 'S . #') and 
        contiguous characters (e.g., 'S.#').
        
        Characters:
          '#' : Wall
          '.' : Open space
          'S' : Start position
          'G' : Goal position
          ' ' : Open space (fallback)
        """
        raw_lines = [line.strip() for line in text_map.strip().split('\n') if line.strip()]
        if not raw_lines:
            raise ValueError("Empty text map provided.")
            
        # Detect if space-separated
        # If the first line has spaces within it, it's likely space-separated
        is_space_separated = ' ' in raw_lines[0]
        
        parsed_lines = []
        for line in raw_lines:
            if is_space_separated:
                cells = line.split()
            else:
                cells = list(line)
            parsed_lines.append(cells)
            
        height = len(parsed_lines)
        width = max(len(row) for row in parsed_lines)
        
        grid = [[False for _ in range(width)] for _ in range(height)]
        start = None
        goal = None
        
        for r in range(height):
            # Pad row cells if they are of uneven length
            row_cells = parsed_lines[r]
            if len(row_cells) < width:
                row_cells += ['.'] * (width - len(row_cells))
                
            for c in range(width):
                char = row_cells[c]
                if char == '#':
                    grid[r][c] = True
                elif char == 'S':
                    start = (r, c)
                elif char == 'G':
                    goal = (r, c)
                
        # Fallbacks if start or goal are not specified
        if start is None:
            start = (0, 0)
        if goal is None:
            goal = (height - 1, width - 1)
            
        # Ensure start and goal are not marked as walls
        grid[start[0]][start[1]] = False
        grid[goal[0]][goal[1]] = False
        
        return cls(height, width, grid, start, goal)

    @classmethod
    def generate_random(cls, height, width, wall_density=0.25, start=None, goal=None):
        """
        Generates a random maze with walls distributed according to wall_density.
        
        :param height: Number of rows
        :param width: Number of columns
        :param wall_density: Fraction of cells that should be walls (0.0 to 0.7)
        :param start: Custom start position (default is top-left)
        :param goal: Custom goal position (default is bottom-right)
        """
        start = start if start is not None else (0, 0)
        goal = goal if goal is not None else (height - 1, width - 1)
        
        grid = [[False for _ in range(width)] for _ in range(height)]
        
        for r in range(height):
            for c in range(width):
                # Never place walls at start or goal
                if (r, c) == start or (r, c) == goal:
                    continue
                if random.random() < wall_density:
                    grid[r][c] = True
                    
        return cls(height, width, grid, start, goal)
        
    def to_text(self, path=None, visited=None):
        """
        Returns a string representation of the maze.
        If a path or visited nodes are provided, they are drawn on the grid.
        """
        path_set = set(path) if path else set()
        visited_set = set(visited) if visited else set()
        
        lines = []
        for r in range(self.height):
            line_chars = []
            for c in range(self.width):
                pos = (r, c)
                if pos == self.start:
                    line_chars.append('S')
                elif pos == self.goal:
                    line_chars.append('G')
                elif self.grid[r][c]:
                    line_chars.append('#')
                elif pos in path_set:
                    line_chars.append('*')
                elif pos in visited_set:
                    line_chars.append('x')
                else:
                    line_chars.append('.')
            lines.append(" ".join(line_chars))
        return "\n".join(lines)
