class Node:
    """
    Represents a cell/node in the maze grid for the A* search algorithm.
    """
    def __init__(self, position, parent=None):
        self.position = position  # (x, y) tuple
        self.parent = parent      # Reference to parent Node

        self.g = 0.0              # Cost from start to current node
        self.h = 0.0              # Heuristic cost to goal
        self.f = 0.0              # Total cost (g + h)

    def __lt__(self, other):
        """
        Comparison operator for the priority queue (heapq).
        Prioritizes nodes with lower f-score. If f-scores are equal,
        breaks ties by prioritizing the node with the lower h-score (closer to goal).
        """
        if abs(self.f - other.f) < 1e-9:
            return self.h < other.h
        return self.f < other.f

    def __eq__(self, other):
        """
        Check equality based on grid position.
        """
        if not isinstance(other, Node):
            return False
        return self.position == other.position

    def __hash__(self):
        """
        Hash based on position so nodes can be placed in sets.
        """
        return hash(self.position)

    def __repr__(self):
        return f"Node(pos={self.position}, g={self.g:.2f}, h={self.h:.2f}, f={self.f:.2f})"
