"""
GRAPHS — BLOCK 7: Implicit graphs and state spaces.   Run:  python3 gblock7.py

      127  ladder_length
      433  min_mutation
      752  open_lock
      909  snakes_and_ladders
      815  num_buses_to_destination
     1129  shortest_alternating_paths
     1293  shortest_path_elim
     1197  min_knight_moves
      126  find_ladders

RULES
    06-graphs-block7.md CLOSED. No LeetCode tab. Notes down.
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


# --- LC 127 ladder length ---------------------------------------
def ladder_length(beginWord, endWord, wordList):
    """Shortest transformation length in WORDS, or 0."""
    return TODO


# --- LC 433 min mutation ----------------------------------------
def min_mutation(startGene, endGene, bank):
    """Fewest single-character mutations, or -1. Alphabet ACGT."""
    return TODO


# --- LC 752 open lock -------------------------------------------
def open_lock(deadends, target):
    """Fewest turns from '0000' to target, never landing on a deadend. -1 if impossible."""
    return TODO


# --- LC 909 snakes and ladders ----------------------------------
def snakes_and_ladders(board):
    """Fewest moves to reach n*n. Boustrophedon numbering. -1 if impossible."""
    return TODO


# --- LC 815 num buses to destination ----------------------------
def num_buses_to_destination(routes, source, target):
    """Fewest BUSES from source to target, or -1."""
    return TODO


# --- LC 1129 shortest alternating paths --------------------------
def shortest_alternating_paths(n, redEdges, blueEdges):
    """Shortest colour-alternating path from 0 to each node; -1 if none."""
    return TODO


# --- LC 1293 shortest path elim ----------------------------------
def shortest_path_elim(grid, k):
    """Shortest path corner to corner removing at most k obstacles, or -1."""
    return TODO


# --- LC 1197 min knight moves ------------------------------------
def min_knight_moves(x, y):
    """Fewest knight moves from (0,0) to (x,y) on an INFINITE board."""
    return TODO


# --- LC 126 find ladders ----------------------------------------
def find_ladders(beginWord, endWord, wordList):
    """ALL shortest transformation sequences."""
    return TODO


if __name__ == "__main__":
    run_block(7, globals(), START)
