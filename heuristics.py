import math

def manhattan_distance(pos1, pos2):
    """
    Computes the Manhattan distance between two points: |x1 - x2| + |y1 - y2|.
    Best suited for 4-directional grid movement.
    
    :param pos1: Tuple (x1, y1)
    :param pos2: Tuple (x2, y2)
    :return: float Manhattan distance
    """
    return float(abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1]))

def euclidean_distance(pos1, pos2):
    """
    Computes the Euclidean distance between two points: sqrt((x1 - x2)^2 + (y1 - y2)^2).
    Best suited for 8-directional movement or free-space navigation.
    
    :param pos1: Tuple (x1, y1)
    :param pos2: Tuple (x2, y2)
    :return: float Euclidean distance
    """
    return float(math.sqrt((pos1[0] - pos2[0])**2 + (pos1[1] - pos2[1])**2))
