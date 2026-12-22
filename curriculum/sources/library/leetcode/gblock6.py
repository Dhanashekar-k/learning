"""
GRAPHS — BLOCK 6: Union-find.   Run:  python3 gblock6.py

      684  find_redundant_connection
     1319  make_connected
      947  remove_stones
      990  equations_possible
     1061  smallest_equivalent_string
      721  accounts_merge

RULES
    06-graphs-block6.md CLOSED. No LeetCode tab. Notes down.
    Write each one from the blank stub. If a function is still `return TODO`
    the grader says so and gives you a hint instead of a failure.
    Target for the whole file: 60 minutes.
"""
import time
from collections import deque, defaultdict
import heapq
from graphs_cases import TODO, run_block, Node

START = time.time()
INF = float('inf')

D4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
D8 = tuple((a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0))


# --- LC 684 find redundant connection ---------------------------
def find_redundant_connection(edges):
    """The edge to remove so a tree remains. Nodes are 1..n."""
    return TODO


# --- LC 1319 make connected --------------------------------------
def make_connected(n, connections):
    """Fewest cable moves to connect everything, or -1."""
    return TODO


# --- LC 947 remove stones ---------------------------------------
def remove_stones(stones):
    """Most stones removable (a stone may go if it shares a row or column)."""
    return TODO


# --- LC 990 equations possible ----------------------------------
def equations_possible(equations):
    """Are these ==/!= equations satisfiable?"""
    return TODO


# --- LC 1061 smallest equivalent string --------------------------
def smallest_equivalent_string(s1, s2, baseStr):
    """Lexicographically smallest equivalent string."""
    return TODO


# --- LC 721 accounts merge --------------------------------------
def accounts_merge(accounts):
    """Merge accounts sharing an email. Two people MAY share a name."""
    return TODO


if __name__ == "__main__":
    run_block(6, globals(), START)
