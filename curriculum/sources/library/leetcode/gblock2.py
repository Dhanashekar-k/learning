"""
GRAPHS — BLOCK 2: Grid BFS: shortest path and multi-source.   Run:  python3 gblock2.py

     1091  shortest_path_binary_matrix
      994  oranges_rotting
      542  update_matrix
      286  walls_and_gates
     1162  max_distance
      934  shortest_bridge
     1926  nearest_exit

RULES
    06-graphs-block2.md CLOSED. No LeetCode tab. Notes down.
    Write each one from the blank stub. If a function is still `return TODO`
    the grader says so and gives you a hint instead of a failure.
    Target for the whole file: 75 minutes.
"""
import time
from collections import deque, defaultdict
import heapq
from graphs_cases import TODO, run_block, Node

START = time.time()
INF = float('inf')

D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
D8 = tuple((a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0))


# --- LC 1091 shortest path binary matrix -------------------------
def shortest_path_binary_matrix(grid):
    """Shortest clear path corner to corner, 8-DIRECTIONAL. Length in CELLS. -1 if none."""
    return TODO


# --- LC 994 oranges rotting -------------------------------------
def oranges_rotting(grid):
    """Minutes until no fresh orange remains, or -1. 0=empty 1=fresh 2=rotten."""
    return TODO


# --- LC 542 update matrix ---------------------------------------
def update_matrix(mat):
    """For each cell, the distance to the nearest 0."""
    return TODO


# --- LC 286 walls and gates -------------------------------------
def walls_and_gates(rooms):
    """Fill each empty room with the distance to its nearest gate. -1=wall, 0=gate, 2147483647=empty."""
    return TODO


# --- LC 1162 max distance ----------------------------------------
def max_distance(grid):
    """The water cell farthest from any land; return that distance, or -1."""
    return TODO


# --- LC 934 shortest bridge -------------------------------------
def shortest_bridge(grid):
    """Fewest 0s to flip to connect the two islands."""
    return TODO


# --- LC 1926 nearest exit ----------------------------------------
def nearest_exit(maze, entrance):
    """Steps to the nearest exit (an empty BORDER cell that is not the entrance), or -1."""
    return TODO


if __name__ == "__main__":
    run_block(2, globals(), START)
