"""
GRAPHS — BLOCK 4: Reverse the direction, seed from the border.   Run:  python3 gblock4.py

      130  solve_surrounded
      417  pacific_atlantic
     1020  num_enclaves

RULES
    06-graphs-block4.md CLOSED. No LeetCode tab. Notes down.
    Write each one from the blank stub. If a function is still `return TODO`
    the grader says so and gives you a hint instead of a failure.
    Target for the whole file: 90 minutes.
"""
import time
from collections import deque, defaultdict
import heapq
from graphs_cases import TODO, run_block, Node

START = time.time()
INF = float('inf')

D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
D8 = tuple((a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0))


# --- LC 130 solve surrounded ------------------------------------
def solve_surrounded(board):
    """Capture every 'O' region not touching the border. Mutate and return board."""
    return TODO


# --- LC 417 pacific atlantic ------------------------------------
def pacific_atlantic(heights):
    """Cells from which water reaches BOTH oceans. Water flows to equal-or-lower."""
    return TODO


# --- LC 1020 num enclaves ----------------------------------------
def num_enclaves(grid):
    """Count land cells you cannot walk off the border from."""
    return TODO


if __name__ == "__main__":
    run_block(4, globals(), START)
