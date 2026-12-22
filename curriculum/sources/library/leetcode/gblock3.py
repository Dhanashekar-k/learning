"""
GRAPHS — BLOCK 3: DFS on general graphs.   Run:  python3 gblock3.py

      547  find_circle_num
      323  count_components
     1971  valid_path
      841  can_visit_all_rooms
      133  clone_graph
      785  is_bipartite
      886  possible_bipartition
      802  eventual_safe_nodes
     2316  count_pairs
      997  find_judge
      261  valid_tree

RULES
    06-graphs-block3.md CLOSED. No LeetCode tab. Notes down.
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


# --- LC 547 find circle num -------------------------------------
def find_circle_num(isConnected):
    """Number of provinces. The input is an n x n ADJACENCY MATRIX."""
    return TODO


# --- LC 323 count components ------------------------------------
def count_components(n, edges):
    """Number of connected components. Isolated nodes count."""
    return TODO


# --- LC 1971 valid path ------------------------------------------
def valid_path(n, edges, source, destination):
    """Does a path exist from source to destination?"""
    return TODO


# --- LC 841 can visit all rooms ---------------------------------
def can_visit_all_rooms(rooms):
    """Start in room 0 with its keys. Can you visit every room?"""
    return TODO


# --- LC 133 clone graph -----------------------------------------
def clone_graph(node):
    """Deep copy the graph. Node has .val and .neighbors. Handle None."""
    return TODO


# --- LC 785 is bipartite ----------------------------------------
def is_bipartite(graph):
    """graph[u] is u's neighbour list. Can the nodes be 2-coloured? May be disconnected."""
    return TODO


# --- LC 886 possible bipartition --------------------------------
def possible_bipartition(n, dislikes):
    """Split people 1..n into two groups so no disliking pair shares one."""
    return TODO


# --- LC 802 eventual safe nodes ---------------------------------
def eventual_safe_nodes(graph):
    """Nodes from which EVERY path reaches a terminal node. Ascending."""
    return TODO


# --- LC 2316 count pairs -----------------------------------------
def count_pairs(n, edges):
    """Number of unordered pairs of nodes that cannot reach each other."""
    return TODO


# --- LC 997 find judge ------------------------------------------
def find_judge(n, trust):
    """The town judge (trusts nobody, trusted by all n-1), or -1."""
    return TODO


# --- LC 261 valid tree ------------------------------------------
def valid_tree(n, edges):
    """Is this undirected graph a tree?"""
    return TODO


if __name__ == "__main__":
    run_block(3, globals(), START)
