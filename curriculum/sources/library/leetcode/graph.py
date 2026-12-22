"""
graph.py — local practice harness for graph problems.
Put this next to your solution files and `from graph import *`.
Python 3 only.  Companion to `tree.py`.

Sections:
    A. constants          DIRS4, DIRS8
    B. build              adjacency lists, matrices, grids, from every input format
    C. generate           random graphs and grids, and the shapes that break things
    D. inspect            show_grid, show_adj, stats
    E. instrument         counted BFS — measure pushes, not vibes
    F. GRADING TRUTH      reference implementations. Do not read before the exit test.
    G. check              the reporter every gblockN.py uses
"""
from collections import deque, defaultdict
import random

# ============================================================ A. constants

DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))
DIRS8 = tuple((a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0))


# ============================================================ B. build

def adj_from_edges(edges, n=None, directed=False, weighted=False):
    """Edge list -> adjacency list (a plain dict of lists).

    n is the node count when nodes are 0..n-1; pass it so ISOLATED NODES exist
    as keys. Leaving it None is the single most common source of KeyError in a
    graph problem, because a node in no edge simply never appears.
    """
    adj = {i: [] for i in range(n)} if n is not None else defaultdict(list)
    for e in edges:
        if weighted:
            u, v, w = e
            adj.setdefault(u, []) if n is None else None
            adj[u].append((v, w))
            if not directed:
                adj[v].append((u, w))
        else:
            u, v = e
            adj[u].append(v)
            if not directed:
                adj[v].append(u)
    return dict(adj)


def adj_from_matrix(mat):
    """n x n 0/1 adjacency matrix -> adjacency list. LC 547's input format."""
    n = len(mat)
    return {i: [j for j in range(n) if i != j and mat[i][j]] for i in range(n)}


def matrix_from_adj(adj, n):
    """Adjacency list -> n x n matrix. Diagonal is 1, matching LC 547."""
    m = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
    for u, vs in adj.items():
        for v in vs:
            m[u][v] = 1
    return m


def grid(s, cast=None):
    r"""Multiline string -> grid. Whitespace inside a row is ignored.

        grid('''
            1 1 0
            0 1 0
        ''')                       -> [[1,1,0],[0,1,0]]
        grid('##.\n..#', cast=str) -> [['#','#','.'],['.','.','#']]

    Default cast: int if every char is a digit, else str.
    """
    rows = [r.strip() for r in s.strip().splitlines()]
    rows = [[c for c in r if not c.isspace()] for r in rows if r]
    if cast is None:
        cast = int if all(c.isdigit() for r in rows for c in r) else str
    return [[cast(c) for c in r] for r in rows]


def dims(g):
    """(R, C) with the empty-grid guard you will forget to write."""
    if not g or not g[0]:
        return 0, 0
    return len(g), len(g[0])


def in_bounds(g, r, c):
    """The guard, spelled out. Both lower bounds are load-bearing — see 06-graphs.md section 3."""
    R, C = dims(g)
    return 0 <= r < R and 0 <= c < C


def neighbours(g, r, c, dirs=DIRS4, passable=None):
    """Every in-bounds neighbour of (r,c). passable(value) filters; default: all."""
    R, C = dims(g)
    for dr, dc in dirs:
        nr, nc = r + dr, c + dc
        if 0 <= nr < R and 0 <= nc < C and (passable is None or passable(g[nr][nc])):
            yield nr, nc


# ============================================================ C. generate

def rand_graph(n, p=0.3, directed=False, seed=None):
    """Erdos-Renyi. Every node 0..n-1 is a key even if isolated."""
    rng = random.Random(seed)
    adj = {i: [] for i in range(n)}
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if directed:
                if rng.random() < p:
                    adj[i].append(j)
            elif i < j and rng.random() < p:
                adj[i].append(j); adj[j].append(i)
    return adj


def rand_dag(n, p=0.3, seed=None):
    """Guaranteed acyclic: edges only go from a lower index to a higher one."""
    rng = random.Random(seed)
    adj = {i: [] for i in range(n)}
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                adj[i].append(j)
    return adj


def rand_grid(R, C, p_land=0.5, seed=None, land=1, water=0):
    rng = random.Random(seed)
    return [[land if rng.random() < p_land else water for _ in range(C)] for _ in range(R)]


def edges_of(adj, directed=False):
    """Adjacency list -> edge list. Deduplicates for undirected graphs."""
    out = []
    for u, vs in adj.items():
        for v in vs:
            if directed or u <= v:
                out.append((u, v))
    return out


# --- the shapes that break things -----------------------------------------

def torus_trap(R=3, C=1):
    """The smallest grid where a missing `0 <=` merges two islands.

    Returns (grid, correct_island_count). Row 0 and row R-1 of column 0 are
    land; nothing else is. With the bounds check written `nr < R` the two are
    'adjacent' via grid[-1].
    """
    g = [[0] * C for _ in range(R)]
    g[0][0] = 1
    g[R - 1][0] = 1
    return g, 2


def deep_grid(s=40):
    """All-ones s x s grid. Recursive DFS snakes, so the stack depth is ~s*s.
    Blows the default 1000-frame limit somewhere around s = 32."""
    return [[1] * s for _ in range(s)]


def open_grid(R, C):
    return [[0] * C for _ in range(R)]


# ============================================================ D. inspect

def show_grid(g, blank='.', sep=''):
    """Print a grid. 0/'0' render as `blank` so shapes are visible."""
    for row in g:
        print(sep.join(blank if str(x) in ('0',) else str(x) for x in row))


def show_adj(adj):
    for u in sorted(adj, key=str):
        print(f"  {u!r:>8} -> {adj[u]}")


def stats(adj, directed=False):
    """Everything you'd want to know about a graph's shape, in one call."""
    V = len(adj)
    deg_sum = sum(len(vs) for vs in adj.values())
    E = deg_sum if directed else deg_sum // 2
    degs = [len(vs) for vs in adj.values()] or [0]
    return {"V": V, "E": E, "avg_deg": deg_sum / V if V else 0,
            "max_deg": max(degs), "min_deg": min(degs),
            "components": _ref_components_adj(adj) if not directed else None,
            "dense?": E > V * V / 4}


def grid_stats(R, C):
    """What V and E actually are for a grid. Section 11 of 06-graphs.md."""
    return {"V": R * C,
            "E4": 2 * R * C - R - C,
            "E8": 4 * R * C - 3 * R - 3 * C + 2}


# ============================================================ E. instrument

def counted_bfs(adj, src, mark="enqueue"):
    """BFS that reports its own work. mark is 'enqueue' or 'dequeue'.

    Returns (dist, pushes, pops). Use it to see for yourself that
    mark-on-dequeue costs a factor of E/V and changes no answer -- as long as
    the distance rides in the queue rather than being written unguarded.
    """
    pushes = pops = 0
    if mark == "enqueue":
        dist = {src: 0}
        q = deque([src])
        while q:
            u = q.popleft(); pops += 1
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v); pushes += 1
        return dist, pushes, pops
    seen, dist = set(), {}
    q = deque([(src, 0)])
    while q:
        u, d = q.popleft(); pops += 1
        if u in seen:
            continue
        seen.add(u); dist[u] = d
        for v in adj[u]:
            if v not in seen:
                q.append((v, d + 1)); pushes += 1
    return dist, pushes, pops


# ====================================================== F. GRADING TRUTH
# Reference implementations, used to grade your answers. They are correct and
# boring. DO NOT READ THIS SECTION before you have passed the exit test --
# reading a solution feels like learning and mostly is not.
# ======================================================================

def ref_bfs_dist(adj, src):
    dist = {src: 0}
    q = deque([src])
    while q:
        u = q.popleft()
        for v in adj.get(u, ()):
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist


def _ref_components_adj(adj):
    seen, c = set(), 0
    for s in adj:
        if s in seen:
            continue
        c += 1
        st = [s]; seen.add(s)
        while st:
            u = st.pop()
            for v in adj.get(u, ()):
                if v not in seen:
                    seen.add(v); st.append(v)
    return c


def ref_components(n, edges):
    return _ref_components_adj(adj_from_edges(edges, n=n))


def ref_has_cycle_undirected(n, edges):
    """|E| >= |V| in some component. Computed by union-find so it cannot share
    a bug with the DFS version you are being graded against."""
    p = list(range(n))
    def f(x):
        while p[x] != x:
            p[x] = p[p[x]]; x = p[x]
        return x
    for u, v in edges:
        ru, rv = f(u), f(v)
        if ru == rv:
            return True
        p[rv] = ru
    return False


def ref_has_cycle_directed(n, edges):
    """Kahn: if fewer than n nodes ever reach in-degree 0, a cycle exists."""
    adj = defaultdict(list); indeg = [0] * n
    for u, v in edges:
        adj[u].append(v); indeg[v] += 1
    q = deque(i for i in range(n) if indeg[i] == 0)
    seen = 0
    while q:
        u = q.popleft(); seen += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return seen != n


def ref_topo(n, edges):
    """edges are (u, v) meaning u BEFORE v. [] means a cycle."""
    adj = defaultdict(list); indeg = [0] * n
    for u, v in edges:
        adj[u].append(v); indeg[v] += 1
    q = deque(i for i in range(n) if indeg[i] == 0)
    out = []
    while q:
        u = q.popleft(); out.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return out if len(out) == n else []


def topo_is_valid(n, edges, order):
    """Grade ANY valid ordering, not one blessed answer. Use this, not ==."""
    if len(order) != n or sorted(order) != list(range(n)):
        return False
    pos = {c: i for i, c in enumerate(order)}
    return all(pos[u] < pos[v] for u, v in edges)


def ref_grid_dist(g, srcs, passable=lambda v: v == 0, dirs=DIRS4):
    """Multi-source BFS distances. Unreachable cells are absent from the dict."""
    R, C = dims(g)
    dist = {}
    q = deque()
    for r, c in srcs:
        if 0 <= r < R and 0 <= c < C:
            dist[(r, c)] = 0; q.append((r, c))
    while q:
        r, c = q.popleft()
        for nr, nc in neighbours(g, r, c, dirs, passable):
            if (nr, nc) not in dist:
                dist[(nr, nc)] = dist[(r, c)] + 1
                q.append((nr, nc))
    return dist


def ref_islands(g, land=1, dirs=DIRS4):
    R, C = dims(g)
    seen, n = set(), 0
    for i in range(R):
        for j in range(C):
            if g[i][j] != land or (i, j) in seen:
                continue
            n += 1
            st = [(i, j)]; seen.add((i, j))
            while st:
                r, c = st.pop()
                for nr, nc in neighbours(g, r, c, dirs, lambda v: v == land):
                    if (nr, nc) not in seen:
                        seen.add((nr, nc)); st.append((nr, nc))
    return n


class RefDSU:
    """Grading reference only. Write your own from scratch for the exit test."""
    def __init__(self, n):
        self.p = list(range(n)); self.r = [0] * n; self.count = n
    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]; x = self.p[x]
        return x
    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.r[ra] < self.r[rb]:
            ra, rb = rb, ra
        self.p[rb] = ra
        if self.r[ra] == self.r[rb]:
            self.r[ra] += 1
        self.count -= 1
        return True


# ============================================================ G. check

TODO = object()


def check(label, fn, cases, key=None, hint=None, width=24):
    """Run fn over (args, want) pairs. args is a tuple, or a single value.

    key(got, want, args) -> bool  lets you accept ANY valid answer (topological
    orders, island labellings) instead of one blessed output.
    Returns True iff every case passes. Prints the FIRST failure only.
    """
    for args, want in cases:
        a = args if isinstance(args, tuple) else (args,)
        try:
            got = fn(*a)
        except Exception as e:
            print(f"  FAIL  {label:{width}} {str(args)[:34]:36} {type(e).__name__}: {e}")
            if hint: print(f"        hint: {hint}")
            return False
        ok = key(got, want, a) if key else (got == want)
        if not ok:
            print(f"  FAIL  {label:{width}} {str(args)[:34]:36} got {got}  want {want}")
            if hint: print(f"        hint: {hint}")
            return False
    print(f"  PASS  {label:{width}} all {len(cases)} cases")
    return True


def written(fn, *probe):
    """True if fn does not just `return TODO`."""
    try:
        return fn(*probe) is not TODO
    except Exception:
        return True


if __name__ == "__main__":
    print("graph.py self-test")
    g = grid("""
        1 1 0
        0 1 0
        0 0 1
    """)
    assert dims(g) == (3, 3)
    assert ref_islands(g) == 2, ref_islands(g)
    assert ref_islands(g, dirs=DIRS8) == 1
    t, want = torus_trap()
    assert ref_islands(t) == want
    a = adj_from_edges([(0, 1), (1, 2), (3, 4)], n=5)
    assert ref_components(5, [(0, 1), (1, 2), (3, 4)]) == 2
    assert ref_bfs_dist(a, 0) == {0: 0, 1: 1, 2: 2}
    assert ref_topo(3, [(0, 1), (1, 2)]) == [0, 1, 2]
    assert ref_topo(2, [(0, 1), (1, 0)]) == []
    assert topo_is_valid(3, [(0, 1), (1, 2)], [0, 1, 2])
    assert not topo_is_valid(3, [(0, 1), (1, 2)], [2, 1, 0])
    assert ref_has_cycle_undirected(2, [(0, 1)]) is False
    assert ref_has_cycle_undirected(3, [(0, 1), (1, 2), (2, 0)]) is True
    assert ref_has_cycle_directed(4, [(0, 1), (0, 2), (1, 3), (2, 3)]) is False
    assert ref_has_cycle_directed(2, [(0, 1), (1, 0)]) is True
    assert adj_from_matrix([[1, 1, 0], [1, 1, 0], [0, 0, 1]]) == {0: [1], 1: [0], 2: []}
    assert grid_stats(300, 300) == {"V": 90000, "E4": 179400, "E8": 358202}
    d = RefDSU(5)
    for u, v in [(0, 1), (1, 2), (3, 4)]: d.union(u, v)
    assert d.count == 2 and d.union(0, 2) is False
    big = rand_graph(400, 0.5, seed=1)
    de, pe, _ = counted_bfs(big, 0, "enqueue")
    dd, pd, _ = counted_bfs(big, 0, "dequeue")
    assert de == dd, "mark-on-dequeue changed an answer -- it should not"
    print(f"  ok. mark-on-enqueue pushes={pe}  mark-on-dequeue pushes={pd}"
          f"  ratio={pd/pe:.1f}x  (same distances)")
    print("  all self-tests pass")
