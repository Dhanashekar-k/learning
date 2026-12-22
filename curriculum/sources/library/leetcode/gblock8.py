"""
GRAPHS — BLOCK 8: Weighted graphs.   Run:  python3 gblock8.py

      399  calc_equation
      787  find_cheapest_price
      743  network_delay_time
     1631  minimum_effort_path
      778  swim_in_water
     1584  min_cost_connect_points
     1192  critical_connections
      332  find_itinerary
      329  longest_increasing_path

RULES
    06-graphs-block8.md CLOSED. No LeetCode tab. Notes down.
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


# --- LC 399 calc equation ---------------------------------------
def calc_equation(equations, values, queries):
    """Answer each query, or -1.0. Note x/x for an unknown x."""
    return TODO


# --- LC 787 find cheapest price ---------------------------------
def find_cheapest_price(n, flights, src, dst, k):
    """Cheapest price using at most k stops, or -1."""
    return TODO


# --- LC 743 network delay time ----------------------------------
def network_delay_time(times, n, k):
    """Time for a signal from k to reach every node, or -1."""
    return TODO


# --- LC 1631 minimum effort path ---------------------------------
def minimum_effort_path(heights):
    """Minimise the LARGEST single height change on the path."""
    return TODO


# --- LC 778 swim in water ---------------------------------------
def swim_in_water(grid):
    """Least time to swim corner to corner (you may move once the water covers both cells)."""
    return TODO


# --- LC 1584 min cost connect points -----------------------------
def min_cost_connect_points(points):
    """Minimum cost to connect all points. Cost is Manhattan distance."""
    return TODO


# --- LC 1192 critical connections --------------------------------
def critical_connections(n, connections):
    """All critical connections (bridges)."""
    return TODO


# --- LC 332 find itinerary --------------------------------------
def find_itinerary(tickets):
    """Use every ticket once, starting at JFK, lexicographically smallest."""
    return TODO


# --- LC 329 longest increasing path -----------------------------
def longest_increasing_path(matrix):
    """Length of the longest strictly increasing path."""
    return TODO


if __name__ == "__main__":
    run_block(8, globals(), START)
