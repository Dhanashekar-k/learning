"""
GRAPHS — STAGE 1 WARM-UPS.        Run:  python3 gwarmups.py

Six functions, typed from a blank file. Each one carries one fact from
`06-graphs-foundations.md`. None of them is an algorithm -- if any takes you
more than four minutes, the gap is vocabulary, not technique.

    1 degree        the definition of adjacency
    2 edge_count    THE HANDSHAKE LEMMA -- sum(deg) // 2
    3 build_adj     both directions, AND isolated vertices as keys
    4 component_of  one traversal == one component
    5 is_tree       F1 -- check E == n-1 BEFORE you traverse
    6 is_bipartite  F6 -- the colour IS the visited marker

Warm-ups 3 and 6 carry the two bugs that follow you all day:
    a vertex in NO edge still exists, and the graph may be DISCONNECTED.

STAGE 1B adds four more. These are a REFRESH -- you have written them before.
Each is graded against brute-force enumeration, not against another copy of
the same idea.

    7  dijkstra              lazy deletion; expands each node exactly once
    8  bfs01                 deque; note it needs the distance guard BFS doesn't
    9  find_cheapest_price   LC 787 -- k+1 rounds, and DO NOT read your own writes
   10  kruskal               sort + DSU; the one cut algorithm worth writing cold

Exit criterion: 1A all six correct within two attempts; 1B all four correct.
"""
import time
from collections import deque, defaultdict
from itertools import combinations, product

INF = float('inf')

START = time.time()
TODO = object()


# --- 1 --------------------------------------------------------------------
def degree(adj, u):
    """How many edge-ends touch u. adj is {vertex: [neighbour, ...]}.
    On a MULTIgraph adj[u] may list the same neighbour twice -- degree counts
    both, so this is not len(set(adj[u]))."""
    return TODO


# --- 2 --------------------------------------------------------------------
def edge_count(adj):
    """Number of UNDIRECTED edges. adj holds both directions.
    One line, using the handshake lemma. Do not build a set of pairs."""
    return TODO


# --- 3 --------------------------------------------------------------------
def build_adj(n, edges):
    """Vertices are 0..n-1. Return {v: [neighbours]} for EVERY v in range(n),
    including vertices that appear in no edge. Undirected."""
    return TODO


# --- 4 --------------------------------------------------------------------
def component_of(adj, s):
    """The SET of vertices reachable from s, including s itself."""
    return TODO


# --- 5 --------------------------------------------------------------------
def is_tree(n, edges):
    """LC 261. Is this undirected graph a tree? Use F1: any two of
    {connected, acyclic, E == n-1} imply the third -- so pick the two that are
    cheapest to check. n >= 1."""
    return TODO


# --- 6 --------------------------------------------------------------------
def is_bipartite(adj):
    """LC 785. Can the vertices be 2-coloured so no edge joins same colours?
    adj is {vertex: [neighbours]}; it may be DISCONNECTED."""
    return TODO


# ===================== STAGE 1B =====================

# --- 7 --------------------------------------------------------------------
def dijkstra(n, edges, src):
    """edges = [(u, v, w)], DIRECTED, all w >= 0. Return {node: distance} for
    the reachable nodes only. Use lazy deletion (skip stale heap entries)."""
    return TODO


# --- 8 --------------------------------------------------------------------
def bfs01(n, edges, src):
    """edges = [(u, v, w)], DIRECTED, every w in {0, 1}. Return {node: distance}
    for reachable nodes. deque: appendleft for w == 0, append for w == 1.
    Unlike plain BFS you still need the `if new < dist.get(v, INF)` guard."""
    return TODO


# --- 9 --------------------------------------------------------------------
def find_cheapest_price(n, flights, src, dst, k):
    """LC 787. flights = [[u, v, price]]. Cheapest src->dst using AT MOST k
    stops, else -1. k stops == k+1 edges. Relax from the PREVIOUS round only."""
    return TODO


# --- 10 -------------------------------------------------------------------
def kruskal(n, edges):
    """edges = [(w, u, v)], UNDIRECTED. Total weight of a minimum spanning
    tree, or -1 if the graph is disconnected."""
    return TODO


# ==========================================================================
#                    STOP. Grading truth below.
# ==========================================================================

def _adj(n, edges):
    a = {i: [] for i in range(n)}
    for u, v in edges:
        a[u].append(v); a[v].append(u)
    return a


def t_edge_count(adj):
    return sum(len(v) for v in adj.values()) // 2


def t_component_of(adj, s):
    seen, st = {s}, [s]
    while st:
        u = st.pop()
        for w in adj.get(u, ()):
            if w not in seen:
                seen.add(w); st.append(w)
    return seen


def t_is_tree(n, edges):
    if len(edges) != n - 1:
        return False
    return len(t_component_of(_adj(n, edges), 0)) == n


def t_is_bipartite(adj):
    col = {}
    for s in adj:
        if s in col: continue
        col[s] = 0; q = deque([s])
        while q:
            u = q.popleft()
            for w in adj[u]:
                if w not in col:
                    col[w] = col[u] ^ 1; q.append(w)
                elif col[w] == col[u]:
                    return False
    return True


G1 = _adj(5, [(0, 1), (1, 2), (3, 4)])
G2 = _adj(4, [(0, 1), (1, 2), (2, 3), (3, 0)])      # 4-cycle: bipartite
G3 = _adj(3, [(0, 1), (1, 2), (2, 0)])              # triangle: NOT bipartite
G4 = _adj(6, [(0, 1), (1, 2), (2, 0), (3, 4)])      # disconnected, one odd cycle
G5 = _adj(4, [])                                    # no edges at all
G6 = {0: [1, 1], 1: [0, 0]}                         # MULTIgraph: double edge

CASES = {
"degree": (degree, [
    ((G1, 1), 2), ((G1, 0), 1), ((G1, 3), 1), ((G5, 2), 0), ((G6, 0), 2),
]),
"edge_count": (edge_count, [
    ((G1,), 3), ((G2,), 4), ((G3,), 3), ((G5,), 0), ((G6,), 2), ((G4,), 4),
]),
"build_adj": (build_adj, [
    ((5, [(0, 1), (1, 2), (3, 4)]), {0: [1], 1: [0, 2], 2: [1], 3: [4], 4: [3]}),
    ((5, [(0, 1)]),                 {0: [1], 1: [0], 2: [], 3: [], 4: []}),
    ((1, []),                       {0: []}),
    ((3, []),                       {0: [], 1: [], 2: []}),
    ((2, [(0, 1), (0, 1)]),         {0: [1, 1], 1: [0, 0]}),
]),
"component_of": (component_of, [
    ((G1, 0), {0, 1, 2}), ((G1, 3), {3, 4}), ((G5, 2), {2}), ((G2, 0), {0, 1, 2, 3}),
]),
"is_tree": (is_tree, [
    ((5, [(0, 1), (0, 2), (0, 3), (1, 4)]), True),
    ((5, [(0, 1), (1, 2), (2, 3), (1, 3), (1, 4)]), False),   # E == n, cycle
    ((4, [(0, 1), (1, 2), (2, 0)]), False),                   # E == n-1 but cyclic + isolated 3
    ((4, [(0, 1), (1, 2)]), False),                           # E < n-1, disconnected
    ((1, []), True),                                          # single vertex IS a tree
    ((2, [(0, 1)]), True),
    ((3, []), False),
]),
"is_bipartite": (is_bipartite, [
    ((G1,), True), ((G2,), True), ((G3,), False), ((G4,), False),
    ((G5,), True), ((_adj(2, [(0, 1)]),), True),
    ((_adj(5, [(0, 1), (1, 2), (2, 0), (3, 4)]),), False),    # DISCONNECTED, odd cycle
]),
}


# ---------- 1B grading truth: brute-force enumeration of every simple path --
def t_brute_sp(n, edges, src, max_edges=None):
    adj = defaultdict(list)
    for u, v, w in edges:
        adj[u].append((v, w))
    best = {src: 0}
    def go(u, cost, used, k):
        if max_edges is not None and k > max_edges:
            return
        if u not in best or cost < best[u]:
            best[u] = cost
        for v, w in adj[u]:
            if v not in used:
                used.add(v); go(v, cost + w, used, k + 1); used.remove(v)
    go(src, 0, {src}, 0)
    return best


def t_brute_mst(n, edges):
    if n == 1:
        return 0
    best = INF
    for combo in combinations(edges, n - 1):
        p = list(range(n))
        def f(x):
            while p[x] != x: p[x] = p[p[x]]; x = p[x]
            return x
        ok = True
        for w, a, b in combo:
            ra, rb = f(a), f(b)
            if ra == rb: ok = False; break
            p[rb] = ra
        if ok: best = min(best, sum(w for w, _, _ in combo))
    return -1 if best == INF else best


W1 = [(0, 1, 4), (0, 2, 1), (2, 1, 2), (1, 3, 5), (2, 3, 8)]
W2 = [(0, 1, 1), (1, 2, 1), (2, 3, 1)]
W3 = [(0, 1, 7)]
Z1 = [(0, 1, 1), (0, 2, 0), (2, 1, 0), (1, 3, 1)]
Z2 = [(0, 1, 0), (1, 2, 0), (0, 2, 1)]
F787 = [[0, 1, 100], [1, 2, 100], [2, 0, 100], [1, 3, 600], [2, 3, 200]]
F2 = [[0, 1, 100], [1, 2, 100], [0, 2, 500]]
M1 = [(3, 0, 1), (1, 1, 2), (2, 0, 2)]
M2 = [(1, 0, 1), (2, 2, 3)]
M3 = [(5, 0, 1), (3, 1, 2), (4, 0, 2), (7, 2, 3)]

CASES_B = {
"dijkstra": (dijkstra, [
    ((4, W1, 0), t_brute_sp(4, W1, 0)),
    ((4, W2, 0), t_brute_sp(4, W2, 0)),
    ((2, W3, 0), {0: 0, 1: 7}),
    ((3, [], 0), {0: 0}),                                  # isolated source
    ((3, [(1, 2, 5)], 0), {0: 0}),                         # nothing reachable
]),
"bfs01": (bfs01, [
    ((4, Z1, 0), t_brute_sp(4, Z1, 0)),
    ((3, Z2, 0), t_brute_sp(3, Z2, 0)),                    # 0-edges beat the 1-edge
    ((2, [(0, 1, 0)], 0), {0: 0, 1: 0}),
    ((1, [], 0), {0: 0}),
]),
"find_cheapest_price": (find_cheapest_price, [
    ((4, F787, 0, 3, 1), 700),      # the classic: in-place relaxation gives 400
    ((4, F787, 0, 3, 0), -1),
    ((3, F2, 0, 2, 1), 200),
    ((3, F2, 0, 2, 0), 500),
    ((2, [], 0, 1, 5), -1),
    ((2, [[0, 1, 5]], 0, 0, 0), 0),                        # src == dst
]),
"kruskal": (kruskal, [
    ((3, M1), t_brute_mst(3, M1)),                         # unsorted gives 4, not 3
    ((4, M2), -1),                                         # disconnected
    ((4, M3), t_brute_mst(4, M3)),
    ((1, []), 0),
    ((2, [(9, 0, 1)]), 9),
]),
}

HINTS_B = {
"dijkstra": "heap of (dist, node); `if d > dist.get(u, INF): continue` skips stale "
            "entries so each node expands exactly once.",
"bfs01":    "deque; appendleft on w==0, append on w==1. Keep the distance guard -- "
            "a 0-edge found later can still improve a node you already queued.",
"find_cheapest_price": "k+1 rounds. Inside a round read from a SNAPSHOT of the "
            "previous round, or one round chains several edges and spends extra stops.",
"kruskal":  "sorted(edges) is the algorithm. Count the edges you accept; if it is "
            "not n-1 the graph was disconnected -> -1.",
}

HINTS = {
"degree":       "len(adj[u]). It is edge-ENDS, so a doubled edge counts twice.",
"edge_count":   "sum(len(v) for v in adj.values()) // 2 -- the handshake lemma.",
"build_adj":    "start from {i: [] for i in range(n)}, NOT a defaultdict fed only "
                "from edges. A vertex in no edge still exists.",
"component_of": "BFS or DFS from s with a visited set; return the visited set.",
"is_tree":      "len(edges) != n-1 -> False immediately. Then ONE traversal from 0 "
                "must reach all n. You never need a cycle detector.",
"is_bipartite": "one colour dict doubling as visited; loop over ALL vertices "
                "because the graph may be disconnected.",
}
COMPARE = {"build_adj": lambda g, w: (isinstance(g, dict) and set(g) == set(w) and
                                      all(sorted(g[k]) == sorted(w[k]) for k in w))}


def _deepcopy_args(a):
    out = []
    for x in a:
        if isinstance(x, dict):
            out.append({k: list(v) for k, v in x.items()})
        elif isinstance(x, list):
            out.append([list(e) if isinstance(e, list) else e for e in x])
        else:
            out.append(x)
    return tuple(out)


def _run(group, hints, width=20):
    score = 0
    for name, (fn, cases) in group.items():
        try:
            if fn(*_deepcopy_args(cases[0][0])) is TODO:
                print(f"  ....  {name:{width}} not written")
                print(f"        hint: {hints[name]}")
                continue
        except Exception:
            pass
        bad = None
        for args, want in cases:
            try:
                got = fn(*_deepcopy_args(args))
            except Exception as e:
                bad = (args, f"{type(e).__name__}: {e}", want); break
            cmp = COMPARE.get(name)
            ok = cmp(got, want) if cmp else (got == want)
            if not ok:
                bad = (args, got, want); break
        if bad is None:
            score += 1
            print(f"  PASS  {name:{width}} all {len(cases)} cases")
        else:
            args, got, want = bad
            print(f"  FAIL  {name:{width}} {str(args)[:36]:38}")
            print(f"        got  {got}")
            print(f"        want {want}")
            print(f"        hint: {hints[name]}")
    return score


def main():
    print("\n  ---- STAGE 1A: vocabulary ----")
    a = _run(CASES, HINTS)
    print("\n  ---- STAGE 1B: the algorithms (refresh) ----")
    b = _run(CASES_B, HINTS_B)

    mins = (time.time() - START) / 60
    print(f"\n  {'=' * 62}")
    print(f"  1A {a}/6    1B {b}/4    total {a+b}/10"
          f"     elapsed {mins:.1f} min  (target 20 + 35)")
    if a == 6 and b == 4:
        print("  Stage 1 done. Answer the ten 1A questions and the eight 1B")
        print("  questions, then go to gblock0.py.")
    else:
        if a < 6:
            print("  1A gaps -> reread section 2 (vocabulary) and section 4 (six facts)")
        if b < 4:
            print("  1B gaps -> reread the matching section: B2 dijkstra, B3 0-1 BFS,")
            print("             B4 bellman-ford/787, B7 kruskal")
    print(f"  {'=' * 62}\n")


# --- an independent check that the grading truth is itself right -----------
def _selftest():
    """Brute-force every labelled graph on <=5 vertices against the truths."""
    def con(n, E):
        return len(t_component_of(_adj(n, E), 0)) == n if n else True
    def acy(n, E):
        p = list(range(n))
        def f(x):
            while p[x] != x: p[x] = p[p[x]]; x = p[x]
            return x
        for u, v in E:
            ru, rv = f(u), f(v)
            if ru == rv: return False
            p[rv] = ru
        return True
    def odd(n, E):
        a = _adj(n, E); found = [False]
        def go(s, cur, path, used):
            if found[0]: return
            for w in a[cur]:
                if w == s and len(path) >= 3:
                    if len(path) % 2: found[0] = True; return
                elif w not in used and w > s:
                    used.add(w); path.append(w); go(s, w, path, used)
                    path.pop(); used.remove(w)
        for s in range(n):
            go(s, s, [s], {s})
            if found[0]: return True
        return False
    tot = 0
    for n in range(1, 6):
        slots = list(combinations(range(n), 2))
        for mask in product((0, 1), repeat=len(slots)):
            E = [e for e, b in zip(slots, mask) if b]
            tot += 1
            assert t_is_tree(n, E) == (con(n, E) and acy(n, E)), (n, E)
            assert t_edge_count(_adj(n, E)) == len(E), (n, E)
            assert t_is_bipartite(_adj(n, E)) == (not odd(n, E)), (n, E)

    # 1B truths, checked against Bellman-Ford and a reference Kruskal
    import random
    rng = random.Random(4)
    for _ in range(400):
        n = rng.randint(1, 5)
        E = [(u, v, rng.randint(1, 9)) for u in range(n) for v in range(n)
             if u != v and rng.random() < 0.5]
        d = [INF] * n
        if n:
            d[0] = 0
            for _ in range(max(n - 1, 0)):
                for u, v, w in E:
                    if d[u] + w < d[v]: d[v] = d[u] + w
            assert t_brute_sp(n, E, 0) == {i: d[i] for i in range(n) if d[i] < INF}
        UE = [(w, u, v) for u, v, w in E if u < v]
        if n > 1:
            p = list(range(n)); tot = 0; used = 0
            def f(x):
                while p[x] != x: p[x] = p[p[x]]; x = p[x]
                return x
            for w, u, v in sorted(UE):
                ru, rv = f(u), f(v)
                if ru != rv: p[rv] = ru; tot += w; used += 1
            assert t_brute_mst(n, UE) == (tot if used == n - 1 else -1), (n, UE)
    return tot_graphs(tot)


def tot_graphs(t):
    return t


if __name__ == "__main__":
    n = _selftest()
    print(f"[grading truth verified against all {n} labelled graphs on <=5 vertices]")
    main()
