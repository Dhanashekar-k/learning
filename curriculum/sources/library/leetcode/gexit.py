"""
GRAPHS — EXIT TEST.   Run:  python3 gexit.py

Three items. No notes, no LeetCode tab, no autocomplete.
The clock starts the moment you open this file.

  1. num_islands   LC 200, cold                       target  5 min
  2. find_order    LC 210, Kahn's, cold               target  6 min
  3. DSU           the class, cold                    target  6 min

Graphs is NOT done until this prints 3/3.

After the code passes, answer the three questions under each item OUT LOUD,
without scrolling. The answers are at the bottom — do not read them first.
"""
import time
from collections import deque, defaultdict
from graphs_cases import TODO, run, CASES, cmp_topo, cmp_dsu_class

START = time.time()


# --- 1 --------------------------------------------------------------------
def num_islands(grid):
    """LC 200. grid holds the CHARACTERS '1' and '0'. Return the island count.

    Then say, without looking:
      a) what a missing `0 <= nr` does, and the 1x3 counterexample
      b) why you are not writing recursive DFS
      c) the complexity, with the reason
    """
    return TODO


# --- 2 --------------------------------------------------------------------
def find_order(numCourses, prerequisites):
    """LC 210. prerequisites[i] = [a, b] means take b BEFORE a.
    Return any valid order, or [] if impossible.

    Then say, without looking:
      a) which way the edges go, checked against n=2, [[1,0]]
      b) why the length check can never catch a reversed graph
      c) why indeg is [0]*n and not a defaultdict
    """
    return TODO


# --- 3 --------------------------------------------------------------------
class DSU:
    """Union-find. find (iterative, path halving), union (by rank, returns False
    when a and b were already joined), and self.count = number of components.

    Then say, without looking:
      a) the alpha(n) sentence, honestly
      b) what p[b] = a breaks, and the 5-node counterexample
    """
    def __init__(self, n):
        self.p = None      # <- replace
        self.r = None
        self.count = None

    def find(self, x):
        return TODO

    def union(self, a, b):
        return TODO


# ==========================================================================

def main():
    score = 0
    print("\n  ITEM 1 — LC 200 Number of Islands, cold")
    d, _ = run(["num_islands"], {"num_islands": num_islands}, START, 5, "item 1")
    score += d

    print("  ITEM 2 — LC 210 Kahn's algorithm, cold")
    d, _ = run(["find_order"], {"find_order": find_order}, START, 11, "item 2")
    score += d

    print("  ITEM 3 — the DSU class, cold")
    ok = cmp_dsu_class(DSU, None, None)
    print(f"  {'PASS' if ok else 'FAIL'}  DSU"
          f"{'' if ok else '   (count, find, union->False, the p[rb]=ra fix, and 200k iterative unions)'}")
    score += ok

    mins = (time.time() - START) / 60
    print(f"\n  {'=' * 64}")
    print(f"  SCORE {score}/3      elapsed since opening the file: {mins:.1f} min  (target 17)")
    print("  " + ("GRAPHS IS DONE. Go to gdrill.py." if score == 3
                  else "Not done. The failing item names the block to redo:"))
    if score < 3:
        print("     item 1 -> block 1     item 2 -> block 5     item 3 -> block 6")
    print(f"  {'=' * 64}\n")


ANSWERS = """
1a. It does not raise. dr is never below -1, so nr is never below -1, and
    grid[-1] is a legal reference to the LAST ROW. The grid becomes a torus.
    Minimal counterexample: [["1","0","1"]] -> 1 island, should be 2.
    Measured: 32% of random 5x5 grids come out silently wrong.
1b. 300x300 = 90,000 cells is allowed; a full-grid DFS snakes to roughly that
    depth; the limit is 1,000 (measured: 32x32 = 1,024 cells already fails).
    On Python 3.10 setrecursionlimit SEGFAULTS rather than raising, so there
    is no escape hatch on this machine.
1c. O(m*n). V = mn, E < 2mn because every cell has at most four neighbours and
    each edge is shared by two cells. Not "O(n)" -- n is ambiguous on a grid.

2a. [a, b] means take b BEFORE a, so the arrow is b -> a and in-degree
    accumulates on a. Check: n=2, [[1,0]] must give [0,1] -- the course with
    no prerequisites comes out FIRST.
2b. Reversing every edge preserves acyclicity, so a backwards DAG is still a
    DAG. Measured over 4,000 random inputs: the length check disagreed 0 times,
    and 2,057/2,057 acyclic inputs produced an INVALID order. LC 207 therefore
    accepts backwards edges on every input; you only find out on 210.
2c. A course appearing in no pair never becomes a key in a defaultdict, so it
    never enters the initial queue and len(order) != n on a valid input.

3a. O(alpha(n)) amortised -- inverse Ackermann, at most 4 for any n you can
    store, so effectively constant. NOT literally O(1): a single find can be
    longer; the bound is amortised over the sequence. Measured at n = 200,000:
    1.28 pointer hops per find with both optimisations, 454.50 with neither.
3b. p[b] = a re-parents the NODE b. Everything else under b's old root stays
    there, so you merge a subtree rather than a set -- while count decrements
    anyway. The count lies and find disagrees with it.
    n=5, edges [(0,1),(0,2),(3,1),(2,1)]: truth 2 components, buggy DSU says 1.
    Measured wrong on 460/4,000 random edge sets.
"""

if __name__ == "__main__":
    main()
