"""
GRAPHS — BLOCK 5: Topological sort.   Run:  python3 gblock5.py

      207  can_finish
      210  find_order
      269  alien_order
     2115  find_all_recipes
      310  find_min_height_trees
     2050  minimum_time
     1462  check_if_prerequisite
     2192  get_ancestors
     3310  remaining_methods

RULES
    06-graphs-block5.md CLOSED. No LeetCode tab. Notes down.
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


# --- LC 207 can finish ------------------------------------------
def can_finish(numCourses, prerequisites):
    """prerequisites[i]=[a,b] means take b BEFORE a. Can you finish?"""
    return TODO


# --- LC 210 find order ------------------------------------------
def find_order(numCourses, prerequisites):
    """Return any valid order, or [] if impossible."""
    return TODO


# --- LC 269 alien order -----------------------------------------
def alien_order(words):
    """Words sorted in an alien alphabet. Return an order of its letters, or ''."""
    return TODO


# --- LC 2115 find all recipes ------------------------------------
def find_all_recipes(recipes, ingredients, supplies):
    """Which recipes can you make?"""
    return TODO


# --- LC 310 find min height trees -------------------------------
def find_min_height_trees(n, edges):
    """All roots giving a minimum-height tree."""
    return TODO


# --- LC 2050 minimum time ----------------------------------------
def minimum_time(n, relations, time):
    """Earliest finish time for all courses (they run in parallel)."""
    return TODO


# --- LC 1462 check if prerequisite -------------------------------
def check_if_prerequisite(n, prerequisites, queries):
    """For each [u,v]: is u a prerequisite of v?"""
    return TODO


# --- LC 2192 get ancestors ---------------------------------------
def get_ancestors(n, edges):
    """For each node, its ancestors in the DAG, ascending."""
    return TODO


# --- LC 3310 remaining methods -----------------------------------
def remaining_methods(n, k, invocations):
    """Remove k and all it reaches, unless something outside calls in."""
    return TODO


if __name__ == "__main__":
    run_block(5, globals(), START)
