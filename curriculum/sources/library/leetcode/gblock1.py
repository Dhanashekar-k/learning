"""
GRAPHS — BLOCK 1: Grid flood fill.   Run:  python3 gblock1.py

      733  flood_fill
      200  num_islands
      695  max_area_of_island
      694  num_distinct_islands
      827  largest_island
      419  count_battleships
      463  island_perimeter

RULES
    06-graphs-block1.md CLOSED. No LeetCode tab. Notes down.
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


# --- LC 733 flood fill ------------------------------------------
def flood_fill(image, sr, sc, color):
    """Flood fill from (sr,sc) with `color`. Return the image."""
    return TODO


# --- LC 200 num islands -----------------------------------------
def num_islands(grid):
    """Count islands. grid holds the CHARACTERS '1' and '0'."""
    return TODO


# --- LC 695 max area of island ----------------------------------
def max_area_of_island(grid):
    """Largest island area (grid holds ints). 0 if there is none."""
    return TODO


# --- LC 694 num distinct islands --------------------------------
def num_distinct_islands(grid):
    """How many islands have DISTINCT shapes (translation counts as the same)."""
    return TODO


# --- LC 827 largest island --------------------------------------
def largest_island(grid):
    """Change at most one 0 to 1. Largest island you can make. n x n."""
    return TODO


# --- LC 419 count battleships -----------------------------------
def count_battleships(board):
    """Count battleships ('X' runs, never touching). Try it with no traversal."""
    return TODO


# --- LC 463 island perimeter ------------------------------------
def island_perimeter(grid):
    """Perimeter of the single island. No traversal needed."""
    return TODO


if __name__ == "__main__":
    run_block(1, globals(), START)
