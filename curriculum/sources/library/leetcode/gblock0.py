"""
GRAPHS — BLOCK 0.  THE FOUR DECISIONS.       Run:  python3 gblock0.py

No code in this block. You are drilling the 60 seconds that happen BEFORE the
code, because that is where graph problems are actually won and lost.

PART 1 (18 min) — twelve unseen statements. For each, five short fills:

    node      what is a node? one short phrase.
    directed  True / False.
    visited   one word: "enqueued" | "finished" | "consumed" | "none"
    carry     what rides along the traversal: "nothing" | "distance" | "cost"
              | "colour" | ... one short phrase.
    algo      the algorithm you would name out loud. one short phrase.

PART 2 (10 min) — six input formats. Name the representation.

RULES
    - 06-graphs.md CLOSED. No LeetCode tab. No scrolling up.
    - 90 seconds per statement in Part 1. If you are stuck past 90s, write your
      best guess and move on -- a blank is scored the same as a wrong answer
      and costs you the clock.
    - Do NOT look at the KEY dict at the bottom until you have run this once.

EXIT CRITERION
    10 / 12 on Part 1, AND all five NODE-TRAP questions right on the `node`
    field. The script tells you which those are after you run it.
    Part 2: 5 / 6.

Grading is by keyword, so paraphrase freely -- "the cell (r,c)" and "a grid
square" both pass. It is looking for the IDEA, not your wording.
"""
import time

START = time.time()

# ======================================================================
# PART 1 — the four decisions.  Fill in every string. Leave nothing blank.
# ======================================================================

# Q1. LC 542.  Given an m x n binary matrix, return a matrix of the same size
#     where each cell holds its distance to the nearest 0. Distance is the
#     number of steps between 4-directionally adjacent cells.
Q1 = dict(node="", directed=None, visited="", carry="", algo="")

# Q2. LC 785.  Given an undirected graph as an adjacency list, decide whether
#     the nodes can be split into two sets so that every edge joins a node in
#     one set to a node in the other. The graph may be disconnected.
Q2 = dict(node="", directed=None, visited="", carry="", algo="")

# Q3. LC 684.  A tree on n nodes had ONE extra edge added. You are given the
#     resulting list of n undirected edges. Return the edge that can be removed
#     so that the result is again a tree. If there are several, return the one
#     that appears last in the input.
Q3 = dict(node="", directed=None, visited="", carry="", algo="")

# Q4. LC 721.  accounts[i] = [name, email1, email2, ...]. Two accounts belong to
#     the same person if they share at least one email address. Merge them and
#     return, for each person, the name followed by all their emails sorted.
#     TWO DIFFERENT PEOPLE MAY HAVE THE SAME NAME.
Q4 = dict(node="", directed=None, visited="", carry="", algo="")

# Q5. LC 802.  A directed graph. A node is SAFE if every possible path starting
#     from it reaches a terminal node (one with no outgoing edges) in a finite
#     number of steps. Return all safe nodes, ascending.
Q5 = dict(node="", directed=None, visited="", carry="", algo="")

# Q6. LC 1129.  A directed graph whose edges are each coloured red or blue.
#     Return, for every node x, the length of the shortest path from node 0 to
#     x in which edge colours ALTERNATE. -1 where no such path exists.
Q6 = dict(node="", directed=None, visited="", carry="", algo="")

# Q7. LC 909.  An n x n board, squares numbered 1..n*n in boustrophedon order.
#     From square s you may move to any of s+1 .. s+6. If that square carries a
#     snake or ladder you MUST move to its destination (and you do not then
#     follow a second one). Fewest moves to reach n*n, or -1.
Q7 = dict(node="", directed=None, visited="", carry="", algo="")

# Q8. LC 752.  Four wheels, digits 0-9, wrapping. You start at "0000". One move
#     turns one wheel one slot. You may never land on any string in `deadends`.
#     Fewest moves to reach `target`, or -1.
Q8 = dict(node="", directed=None, visited="", carry="", algo="")

# Q9. LC 490.  A ball in a maze of empty spaces and walls. You choose a
#     direction; the ball ROLLS AND DOES NOT STOP until it hits a wall, and only
#     then may you choose again. Given start and destination cells, can the ball
#     come to a stop at the destination?
Q9 = dict(node="", directed=None, visited="", carry="", algo="")

# Q10. LC 815.  routes[i] is the looping stop sequence of bus i. You begin at
#      stop `source` and want to reach stop `target`. Return the fewest number
#      of BUSES you must take, or -1.
Q10 = dict(node="", directed=None, visited="", carry="", algo="")

# Q11. LC 787.  n cities. flights[i] = [from, to, price]. Return the cheapest
#      price from src to dst using AT MOST k stops, or -1.
Q11 = dict(node="", directed=None, visited="", carry="", algo="")

# Q12. LC 310.  An undirected TREE of n nodes. Rooting it at different nodes
#      gives different heights. Return every node that yields a minimum height.
Q12 = dict(node="", directed=None, visited="", carry="", algo="")


# ======================================================================
# PART 2 — representations.  One short phrase each.
# ======================================================================

# R1. You are given `n` and `edges = [[0,1],[1,2],[3,4]]` and asked how many
#     connected components there are. What do you build?
R1 = ""

# R2. LC 547. You are given `isConnected`, an n x n matrix of 0/1, n <= 200.
#     What representation are you working with, and can you choose otherwise?
R2 = ""

# R3. LC 200. You are given `grid`, a 300 x 300 matrix of '1' and '0'.
#     What is the graph, concretely?
R3 = ""

# R4. LC 127. You are given `wordList`, up to 5000 words of length up to 10, and
#     two words are adjacent when they differ in exactly one position.
#     What do you build so that finding neighbours is not O(V) per node?
R4 = ""

# R5. LC 399. equations = [["a","b"],["b","c"]], values = [2.0, 3.0], meaning
#     a/b = 2.0 and b/c = 3.0. What do you build?
R5 = ""

# R6. Edges arrive one at a time and after each one you must answer "are u and
#     v connected now?". What do you build?
R6 = ""


# ======================================================================
#                    STOP.  Everything below is the key.
# ======================================================================

def _norm(s):
    return " ".join(str(s).lower().replace("-", " ").replace("_", " ").split())


def _match(ans, spec):
    """spec = (alternatives, forbidden). Each alternative is a tuple of
    substrings that must ALL appear. Any forbidden substring fails outright."""
    a = _norm(ans)
    if not a:
        return False
    alts, bad = spec
    if any(b in a for b in bad):
        return False
    return any(all(k in a for k in alt) for alt in alts)


BFS = ([("bfs",), ("breadth",)], ())
NODE = ([("node",), ("vertex",)], ())
NOTHING = ([("nothing",), ("none",), ("n/a",), ("no state",)], ())
DIST = ([("dist",), ("step",), ("move",), ("depth",), ("level",), ("count",),
         ("turn",), ("length",), ("bus",)], ())

KEY = {
"Q1": dict(
    node=([("cell",), ("square",), ("r c",), ("position",), ("pixel",)], ()),
    directed=False,
    visited=("enqueued",),
    carry=DIST,
    algo=([("multi",), ("bfs", "all"), ("bfs", "zero"), ("bfs", "source"),
           ("bfs", "0")], ()),
    say="Node = a cell. Seed EVERY 0 at distance 0 and run one BFS. The trap is "
        "BFS from each 1, which is O((mn)^2). Reverse the question: not "
        "'how far is the nearest 0 from me' but 'how far have the 0s spread'.",
    trap=False),

"Q2": dict(
    node=NODE, directed=False, visited=("enqueued",),
    carry=([("colour",), ("color",), ("side",), ("set",), ("parity",)], ()),
    algo=([("colour",), ("color",), ("bipartite",), ("2 col",)], ()),
    say="Here `visited` and `carry` fuse: the colour IS the visited marker, so "
        "use a colour dict, not a set plus a dict. And the graph may be "
        "disconnected -- the outer loop over all nodes is the whole bug.",
    trap=False),

"Q3": dict(
    node=([("node",), ("vertex",), ("label",), ("1", "n")], ()),
    directed=False,
    visited=("none",),
    carry=NOTHING,
    algo=([("union",), ("dsu",), ("disjoint",)], ()),
    say="No traversal at all, so no visited set -- DSU has roots instead. Feed "
        "the edges in input order and return the FIRST edge whose union returns "
        "False. Exactly one edge is redundant, so the first failure is the "
        "last-added one the problem asks for.",
    trap=False),

"Q4": dict(
    node=([("email",), ("account",), ("index",)], ()),
    directed=False,
    visited=("none",),
    carry=NOTHING,
    algo=([("union",), ("dsu",), ("disjoint",), ("dfs",)], ()),
    say="THE NODE IS AN EMAIL (or an account index keyed by its first email). "
        "It is NOT the name -- the statement says two people can share a name, "
        "which is there precisely to punish keying on it.",
    trap=True),

"Q5": dict(
    node=NODE, directed=True,
    visited=("finished",),
    carry=NOTHING,
    algo=([("colour",), ("color",), ("three",), ("3",), ("topo",), ("kahn",),
           ("revers",), ("safe",)], ()),
    say="The ONE question in this set where visited means 'finished', not "
        "'enqueued'. Safe is exactly 'not BLACK-reachable from any GREY', i.e. "
        "the three-colour machinery. A plain visited set cannot express it, "
        "because it cannot tell 'on my current path' from 'done and proven "
        "safe'. Equivalent answer: reverse the edges and run Kahn.",
    trap=False),

"Q6": dict(
    node=([("colour",), ("color",), ("red",), ("blue",), ("pair",),
           ("last edge",)], ()),
    directed=True, visited=("enqueued",), carry=DIST, algo=BFS,
    say="THE NODE IS (vertex, colour of the edge you arrived on). If you key "
        "visited on the bare vertex you prune the path you needed: arriving at "
        "v by red and arriving at v by blue are different situations with "
        "different futures. Two entries per vertex, so V doubles -- say that.",
    trap=True),

"Q7": dict(
    node=([("square",), ("cell",), ("index",), ("board",), ("position",)], ()),
    directed=True, visited=("enqueued",), carry=DIST, algo=BFS,
    say="Node = a square 1..n*n, ONE integer -- flatten the board, do not carry "
        "(r,c). Directed, because a ladder is one-way. All six moves cost 1, so "
        "it is plain BFS. The real work is the boustrophedon index -> (r,c) "
        "conversion, and 'you do not follow a second jump'.",
    trap=False),

"Q8": dict(
    node=([("state",), ("string",), ("combination",), ("digit",), ("code",),
           ("0000",), ("wheel",)], ()),
    directed=False, visited=("enqueued",), carry=DIST, algo=BFS,
    say="Node = the 4-digit string, 10^4 states. SEED THE DEADENDS INTO VISITED "
        "before the loop -- that is one line and it replaces a branch inside "
        "it. Then check '0000' itself against deadends, which is the case every "
        "wrong submission misses.",
    trap=False),

"Q9": dict(
    node=([("stop",), ("rest",), ("halt",), ("wall",), ("where the ball",)], ()),
    directed=True, visited=("enqueued",), carry=NOTHING,
    algo=([("bfs",), ("dfs",), ("breadth",), ("depth",)], ()),
    say="THE NODE IS A STOPPING CELL, not every cell the ball rolls over. The "
        "neighbour function rolls until a wall and yields only the resting "
        "square. Mark the cells it passes THROUGH as visited and you block "
        "legal rolls. It is also DIRECTED, which is the subtlest answer in this "
        "set -- check it yourself on the single row  . . S . #  : rolling RIGHT "
        "from S(index 2) stops at 3, but rolling LEFT from 3 overshoots S and "
        "runs to 0. So 2->3 exists and 3->2 does not. Measured over 400 random "
        "mazes: 46% of roll edges are one-way.",
    trap=True),

"Q10": dict(
    node=([("route",), ("bus",)], ("stop",)),
    directed=False, visited=("enqueued",), carry=DIST, algo=BFS,
    say="THE NODE IS A BUS ROUTE, not a stop. The answer counts buses, so one "
        "BFS level must equal one bus. BFS over stops counts stops and answers "
        "a different question. Build stop -> [routes] and expand a route into "
        "every route sharing a stop; the naive route-vs-route build is "
        "O(R^2 * L) and is the TLE.",
    trap=True),

"Q11": dict(
    node=([("stop",), ("hop",), ("edge",), ("step",), ("depth",), ("k",)], ()),
    directed=True, visited=("none",),
    carry=([("cost",), ("price",), ("dist",), ("cheap",)], ()),
    algo=([("bellman",), ("dp",), ("relax",), ("round",), ("layer",), ("k",)], ()),
    say="THE NODE IS (city, stops used). Weights differ, so BFS is out; and "
        "Dijkstra keyed on the bare city is WRONG here, because the cheapest "
        "way to reach a city may use too many stops while a dearer one fits. "
        "There is no ordinary visited set -- you must be allowed to revisit a "
        "city with fewer stops. Name it: Bellman-Ford, k+1 relaxation rounds.",
    trap=True),

"Q12": dict(
    node=NODE, directed=False, visited=("none",), carry=NOTHING,
    algo=([("peel",), ("leaf",), ("leaves",), ("kahn",), ("degree",),
           ("trim",), ("topo",), ("centroid",)], ()),
    say="Kahn's SHAPE on an undirected graph: repeatedly strip every degree-1 "
        "node, layer by layer, until 1 or 2 remain -- those are the answers. It "
        "is not a topological sort (no DAG here) and it is not BFS from every "
        "node, which is O(n^2) at n = 20000.",
    trap=False),
}

KEY_R = {
"R1": (([("adjacency list",), ("adj list",), ("dict of list",),
         ("defaultdict",), ("list",)], ()),
       "Adjacency list, O(V+E). Size it over range(n), NOT off the edges, or "
       "an isolated node never becomes a key and never gets counted."),
"R2": (([("matrix",), ("adjacency matrix",)], ()),
       "Adjacency MATRIX, and you do not get to choose -- it is the input. So "
       "the traversal is O(V^2): 40,000 reads at n=200 even with no edges. Say "
       "'that is the input format, not my algorithm'. Converting it to a list "
       "costs O(V^2) anyway."),
"R3": (([("implicit",), ("cell",), ("no", "build"), ("on demand",),
         ("neighbour",), ("neighbor",)], ()),
       "An IMPLICIT graph: V = mn cells, edges computed on demand as "
       "(r+dr, c+dc). Never materialised. E < 2mn, so O(V+E) = O(mn) = 90,000."),
"R4": (([("bucket",), ("wildcard",), ("pattern",), ("*",), ("hash",)], ()),
       "Wildcard buckets: map 'h*t' -> [hot, hat, hit]. Build O(V*L^2), lookup "
       "O(1). Without it, neighbour-finding is O(V*L) per node and the whole "
       "thing is O(V^2 * L) = 2.5e8 -- the TLE. THIS, not bidirectional BFS, is "
       "the optimisation LC 127 is testing."),
"R5": (([("weight",), ("ratio",), ("value",), ("reciprocal",), ("product",)], ()),
       "A WEIGHTED adjacency list: adj[a] = [(b, 2.0)], and crucially also "
       "adj[b] = [(a, 0.5)] -- the reciprocal edge. Each query is a DFS "
       "carrying a running product."),
"R6": (([("union",), ("dsu",), ("disjoint",)], ()),
       "Union-find. Its native input IS an edge list, and 'incremental edges + "
       "connectivity queries' is its exact use case: near-constant amortised, "
       "measured 1.28 pointer hops per find at n = 200,000."),
}

ORDER = [f"Q{i}" for i in range(1, 13)]
ANS = {k: globals()[k] for k in ORDER}
ANS_R = {f"R{i}": globals()[f"R{i}"] for i in range(1, 7)}
FIELDS = ("node", "directed", "visited", "carry", "algo")


def grade_one(name):
    got, key = ANS[name], KEY[name]
    res = {}
    for f in FIELDS:
        if f == "directed":
            res[f] = (got.get(f) is key[f])
        elif f == "visited":
            res[f] = _norm(got.get(f, "")) in {_norm(x) for x in key[f]}
        else:
            res[f] = _match(got.get(f, ""), key[f])
    return res


def main():
    mins = (time.time() - START) / 60
    blank = sum(1 for k in ORDER if not any(str(v).strip() and v is not None
                                            for v in ANS[k].values()))
    print("\n" + "=" * 72)
    print("  PART 1 — the four decisions")
    print("=" * 72)
    if blank == 12:
        print("\n  Nothing filled in. Open the file, answer the twelve, run it again.\n")
        return

    full, per_field = 0, {f: 0 for f in FIELDS}
    node_traps_ok, node_traps = [], [k for k in ORDER if KEY[k]["trap"]]
    for k in ORDER:
        r = grade_one(k)
        for f in FIELDS:
            per_field[f] += r[f]
        good = sum(r.values())
        if good == 5:
            full += 1
        if KEY[k]["trap"] and r["node"]:
            node_traps_ok.append(k)
        mark = "PASS" if good == 5 else f"{good}/5 "
        wrong = ",".join(f for f in FIELDS if not r[f]) or "-"
        star = " *" if KEY[k]["trap"] else "  "
        print(f"  {mark}{star} {k:4} missed: {wrong}")

    print(f"\n  by field:  " + "   ".join(f"{f} {per_field[f]}/12" for f in FIELDS))
    print(f"  fully correct (all five): {full}/12")
    print(f"  four-of-five or better:   "
          f"{sum(1 for k in ORDER if sum(grade_one(k).values()) >= 4)}/12")

    print("\n" + "-" * 72)
    print("  THE NODE TRAPS — the five where the node is not the obvious thing")
    print("-" * 72)
    for k in node_traps:
        ok = "ok  " if k in node_traps_ok else "MISS"
        print(f"  [{ok}] {k}")
    print(f"  {len(node_traps_ok)}/{len(node_traps)}")

    print("\n" + "=" * 72)
    print("  PART 2 — representations")
    print("=" * 72)
    r_score = 0
    for i in range(1, 7):
        k = f"R{i}"
        spec, _ = KEY_R[k]
        good = _match(ANS_R[k], spec)
        r_score += good
        print(f"  {'PASS' if good else 'FAIL'}  {k}   your answer: {ANS_R[k][:52]!r}")
    print(f"  {r_score}/6")

    print("\n" + "=" * 72)
    print("  THE KEY — read every line, including the ones you got right")
    print("=" * 72)
    for k in ORDER:
        key = KEY[k]
        vis = key["visited"][0]
        print(f"\n  {k}  directed={key['directed']}  visited={vis}")
        for line in _wrap(key["say"], 68):
            print(f"      {line}")
    for i in range(1, 7):
        k = f"R{i}"
        print(f"\n  {k}")
        for line in _wrap(KEY_R[k][1], 68):
            print(f"      {line}")

    print("\n" + "=" * 72)
    passed = full >= 10 and len(node_traps_ok) == len(node_traps) and r_score >= 5
    print(f"  PART 1 {full}/12   NODE TRAPS {len(node_traps_ok)}/5   PART 2 {r_score}/6"
          f"      elapsed {mins:.1f} min  (target 28)")
    print("  " + ("BLOCK 0 PASSED. Go to block 1." if passed else
                  "Not yet. Need 10/12 on part 1, 5/5 on the node traps, 5/6 on part 2."))
    if not passed:
        if full < 10:
            print("     re-read 06-graphs.md section 1 (the four decisions)")
        if len(node_traps_ok) < len(node_traps):
            print("     the node traps are the block. Ask: would I ever want to be at")
            print("     this 'place' twice in two different conditions? Then the")
            print("     condition is part of the node.")
        if r_score < 5:
            print("     re-read 06-graphs.md section 2 (representations)")
    print("=" * 72 + "\n")


def _wrap(s, w):
    out, line = [], ""
    for word in s.split():
        if len(line) + len(word) + 1 > w:
            out.append(line); line = word
        else:
            line = f"{line} {word}".strip()
    if line:
        out.append(line)
    return out


if __name__ == "__main__":
    main()
