import unittest
from maze import Maze
from heuristics import manhattan_distance, euclidean_distance
from astar import a_star_search
from node import Node

class TestAStarMazeSolver(unittest.TestCase):

    def setUp(self):
        # 5x5 simple test maze
        # S . . . .
        # # # # . .
        # . . . . .
        # . # # # #
        # . . . . G
        self.simple_map = """
        S . . . .
        # # # . .
        . . . . .
        . # # # #
        . . . . G
        """
        self.maze = Maze.from_text(self.simple_map)

    def test_node_comparisons(self):
        """Test that nodes compare correctly based on f and h values for priority queue."""
        n1 = Node((0, 0))
        n1.f = 10.0
        n1.h = 5.0
        
        n2 = Node((0, 1))
        n2.f = 8.0
        n2.h = 6.0
        
        n3 = Node((0, 2))
        n3.f = 10.0
        n3.h = 4.0
        
        # n2 has lower f-score than n1
        self.assertTrue(n2 < n1)
        # n3 has same f-score but lower h-score than n1 (tie-breaker)
        self.assertTrue(n3 < n1)
        # Equality check based on position
        self.assertEqual(n1, Node((0, 0)))

    def test_heuristics(self):
        """Test Manhattan and Euclidean calculations."""
        p1 = (0, 0)
        p2 = (3, 4)
        
        # Manhattan: |0-3| + |0-4| = 7
        self.assertEqual(manhattan_distance(p1, p2), 7.0)
        # Euclidean: sqrt((0-3)^2 + (0-4)^2) = sqrt(9 + 16) = 5
        self.assertEqual(euclidean_distance(p1, p2), 5.0)

    def test_astar_orthogonal(self):
        """Test A* solver on a simple map with orthogonal 4-directional moves."""
        results = a_star_search(self.maze, heuristic_func=manhattan_distance, allow_diagonal=False)
        path = results['path']
        
        self.assertIsNotNone(path)
        self.assertEqual(path[0], self.maze.start)
        self.assertEqual(path[-1], self.maze.goal)
        
        # The expected path should go:
        # (0,0) -> (0,1) -> (0,2) -> (0,3) -> (0,4)
        #       -> (1,4) -> (2,4) -> (2,3) -> (2,2) -> (2,1) -> (2,0)
        #       -> (3,0) -> (4,0) -> (4,1) -> (4,2) -> (4,3) -> (4,4)
        # total moves should be 15 positions (including start), i.e. 14 step transitions.
        self.assertEqual(len(path), 15)
        self.assertEqual(results['g_scores'][self.maze.goal], 14.0)

    def test_astar_diagonal(self):
        """Test A* solver with diagonal 8-directional moves allowed."""
        results = a_star_search(self.maze, heuristic_func=euclidean_distance, allow_diagonal=True)
        path = results['path']
        
        self.assertIsNotNone(path)
        self.assertEqual(path[0], self.maze.start)
        self.assertEqual(path[-1], self.maze.goal)
        
        # With diagonals allowed, path should cut corners and be shorter.
        # Cost should be significantly less than 16.0.
        goal_cost = results['g_scores'][self.maze.goal]
        self.assertTrue(goal_cost < 16.0)
        
    def test_unreachable_goal(self):
        """Test that A* correctly reports no path when the goal is blocked."""
        blocked_map = """
        S . . # .
        . . . # .
        # # # # .
        . . # # G
        . . # # #
        """
        blocked_maze = Maze.from_text(blocked_map)
        results = a_star_search(blocked_maze, heuristic_func=manhattan_distance, allow_diagonal=False)
        
        self.assertIsNone(results['path'])
        self.assertTrue(len(results['visited']) > 0)  # Should have explored some nodes before failing

    def test_corner_cutting_prevention(self):
        """Verify that diagonal movements do not slip through diagonal wall gaps (corner cutting)."""
        # S and G are diagonal, separated by two diagonal walls:
        # S #
        # # G
        corner_map = """
        S #
        # G
        """
        corner_maze = Maze.from_text(corner_map)
        # Check standard 8-directional search
        results = a_star_search(corner_maze, heuristic_func=euclidean_distance, allow_diagonal=True)
        # Path should be unreachable because we prevent squeezing between two wall corners
        self.assertIsNone(results['path'])

if __name__ == '__main__':
    unittest.main()
