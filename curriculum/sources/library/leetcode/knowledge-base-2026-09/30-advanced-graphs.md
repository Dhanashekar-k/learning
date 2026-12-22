# 30 — Advanced Graph Algorithms

> This file assumes the graph basics are already yours: BFS, DFS, connected components,
> topological sort, bipartite checking, Dijkstra, Bellman–Ford, Floyd–Warshall, union-find,
> Kruskal, Prim. None of those are re-taught here. What is taught here is what you build
> **on top** of them.
>
> The organising idea, and the reason this file exists in the order it does: **almost
> everything "advanced" about undirected and directed connectivity is one algorithm — a DFS
> that records two integers per vertex.** Entry time `tin[v]`, and `low[v]`, "the earliest
> vertex my subtree can reach without using the edge I came in on". Derive `low` once and
> bridges, articulation points, biconnected components and strongly connected components fall
> out as three or four readings of the same number. Learning them as four separate algorithms
> is the standard mistake; it quadruples what you have to remember and leaves you unable to
> reconstruct any of them under pressure.
>
> The second organising idea, which arrives late in the file but is the one that actually
> wins interviews: **most hard graph problems are not presented as graphs.** The algorithm is
> rarely the hard part. Seeing that "minimum number of moves to turn this string into that
> string" is a BFS on a graph whose vertices are strings — that is the hard part, and Pattern 12
> is about nothing else.

---

## Recognition card

**Structure in one line:** a DFS over a graph, stamping each vertex with an entry time
`tin[v]` and a *reachability summary* `low[v]`; every classical connectivity result is a
comparison between one vertex's `low` and another's `tin`.

**The invariant** (the whole file rests on this one sentence):

> After the DFS finishes vertex `v`, `low[v]` equals the smallest `tin` over: `tin[v]` itself,
> every back edge out of `v`'s DFS subtree, and — in the directed/SCC variant — only those
> targets still on the current DFS stack. Equivalently: **`low[v]` is how far up the DFS tree
> the subtree of `v` can climb without using the tree edge that entered `v`.**

**Signals in the problem statement**

| Phrase | Pattern |
|---|---|
| "critical connection", "single point of failure", "network stays connected if…" | bridges (P1) |
| "removing this **server**/**city** splits the network" | articulation points (P2) |
| "mutually reachable", "everyone can reach everyone", "cycles collapse" | SCC (P3) |
| "add the fewest edges so all pairs are reachable" | condensation DAG (P4) |
| "each node has **exactly one** outgoing edge", `edges[i]` is a single int | functional graph (P5) |
| "use every **edge/ticket/road** exactly once" | Euler (P6) |
| "kth ancestor", "distance between two nodes in a tree", "many queries" | binary lifting (P7) |
| every weight is 0 or 1; "free to keep going straight, costs 1 to turn" | 0-1 BFS (P8) |
| "at most k stops/refuels/obstacles removed" | Dijkstra-with-state (P8) |
| "maximum number of disjoint pairs", "assign each X to at most one Y" | bipartite matching / flow (P9) |
| "minimum number of X to cover/hit every Y" (bipartite) | König: cover = matching (P9) |
| "longest chain/path" and the graph is acyclic | topological DP (P10) |
| "which edges appear in **every**/**some** MST" | MST extras (P11) |
| "minimum operations to turn A into B", fixed small alphabet of moves | state-graph BFS (P12) |

**Anti-signals** — look like this file, are not

| Looks like | Actually is |
|---|---|
| "find *a* cycle" / "detect a cycle" | plain DFS colouring, or union-find. No `low` needed. |
| "number of connected components" (undirected) | union-find or one DFS sweep. |
| "shortest path, all weights equal" | plain BFS. Reaching for Dijkstra costs a log factor for nothing. |
| "shortest path, positive weights, no extra constraint" | plain Dijkstra (file 20-22). |
| "longest path in a **general** graph" | NP-hard. Only a **DAG** makes it linear (P10). |
| "maximum matching in a **general** (non-bipartite) graph" | Blossom algorithm — out of scope for interviews; say so and move on. |
| "min cut in an **undirected** graph, no source/sink" | global min cut → Stoer–Wagner, not max flow from a fixed s. |
| "LCA of two nodes, one query, tree given as pointers" | the 6-line recursive LC 236. Lifting is overkill (P7). |
| "k shortest paths" | modified Dijkstra with a per-node pop counter, not a state product. |

**Cost table** — `V` vertices, `E` edges throughout.

| Operation | Cost | Reason |
|---|---|---|
| `tin`/`tout`/`low` DFS | Θ(V+E) | every vertex pushed once, every edge inspected twice (once per endpoint) |
| bridges | Θ(V+E) | one `low` DFS; the bridge test is O(1) per tree edge |
| articulation points | Θ(V+E) | same DFS, different comparison (`>=` instead of `>`) |
| biconnected components | Θ(V+E) | same DFS plus an edge stack; each edge is pushed and popped once |
| Tarjan SCC | Θ(V+E) | one DFS; each vertex enters and leaves the SCC stack exactly once |
| Kosaraju SCC | Θ(V+E) | two DFS passes plus building the reverse graph, all linear |
| condensation build | Θ(V+E) | one pass over edges, mapping endpoints through `comp[]` |
| topological DP on a DAG | Θ(V+E) | Kahn's queue plus one relaxation per edge |
| Hierholzer Euler | Θ(V+E) | each edge is pushed once and retired once; the "current arc" pointer never rewinds |
| binary lifting build | Θ(V log V) | a `log V`-deep table, one row of length V per level |
| kth ancestor / LCA query | Θ(log V) | one jump per set bit of the distance |
| Euler-tour + sparse table LCA | Θ(V log V) build, Θ(1) query | RMQ over the 2V−1 tour with an overlapping-window sparse table |
| 0-1 BFS | Θ(V+E) | the deque holds at most two distinct distances, so no ordering structure is needed |
| Dijkstra over `V×K` states | O(E·K·log(V·K)) | the state graph has `V·K` vertices and `E·K` edges |
| Edmonds–Karp max flow | O(V·E²) | ≤ `V·E/2` augmentations (shortest-path length is non-decreasing and each critical edge disappears for ≥2 length levels), each found by an O(E) BFS |
| Dinic max flow | O(V²·E) | ≤ V phases (level distance to `t` strictly increases per phase), each blocking flow O(V·E) |
| Dinic, unit capacities | O(E·√V) | after √V phases only √V augmenting paths remain — this is the bipartite-matching bound |
| Kuhn matching | O(V·E) | one augmenting DFS per left vertex, each O(E) |
| second-best MST | O(E log E + E log V) | Kruskal, then one max-edge-on-path query per non-tree edge |

**Template skeleton** — this is *the* skeleton; four of the twelve patterns are edits of it.

```
tin[v] = low[v] = timer++          # stamp on entry
for (w, edge_id) in adj[v]:
    if edge_id is the edge we entered by:   continue      # NOT "if w == parent"
    if w not yet visited:
        recurse(w)
        low[v] = min(low[v], low[w])        # child's reach becomes mine
        # ---- the three readings of the same comparison ----
        # low[w] >  tin[v]  ->  edge (v,w) is a BRIDGE
        # low[w] >= tin[v]  ->  v is an ARTICULATION POINT   (root handled separately)
    else:
        low[v] = min(low[v], tin[w])        # back edge: tin, never low
# directed/SCC variant: the else-branch fires only if w is still ON THE STACK,
# and the test  low[v] == tin[v]  says "v is the root of an SCC — pop it".
```

---

## Trick index

The inventory of *moves*. Scan this when stuck: each line pairs a move with the cue that
should fire it.

1. **Stamp `tin[v]` and `tout[v]` on a DFS and test ancestry with `tin[u] <= tin[v] and tout[v] <= tout[u]`** — reach for it whenever you need "is u an ancestor of v" in O(1), for any number of pairs, on a tree given as edges.
2. **Read a subtree as a contiguous interval `[tin[v], tout[v]]`** — reach for it when a tree problem wants subtree sums, subtree updates or "count descendants with property P": flatten the tree and the problem becomes a 1-D range problem (Fenwick/segment tree, file 28).
3. **Define `low[v]` once, then change only the comparison** — reach for it whenever you catch yourself trying to remember "was it `>` or `>=` for bridges". `>` is bridges (edge), `>=` is articulation (vertex), because a vertex can be reached by the back edge that lands *on it*, an edge cannot.
4. **Skip the parent by EDGE ID, not by vertex** — reach for it always, and especially the moment the constraints do not forbid duplicate edges. Skipping by vertex reports a doubled edge as a bridge.
5. **Update `low[v]` from `tin[w]` on a back edge, never from `low[w]`** — reach for it when your bridge code passes the samples but fails a random test: pulling `low[w]` from a non-tree edge leaks reachability across a cut.
6. **Handle the DFS root of an articulation-point search with its own rule** (`>= 2 tree children`) — reach for it always; applying the non-root rule to the root flags every root, and skipping the root misses every star centre.
7. **Contract each 2-edge-connected component to one node** — reach for it when a problem says "after removing bridges", "make the graph bridgeless", or "add the fewest edges so no edge is critical". The bridge tree is a tree; answer `ceil(leaves/2)`.
8. **Keep an EDGE stack alongside the DFS and pop it at each `low[w] >= tin[v]`** — reach for it when you need biconnected *components* rather than just the cut vertices.
9. **Use the on-stack flag in Tarjan** — reach for it as the single line that distinguishes "back edge inside my current SCC" from "cross edge into an SCC already finished". Without it, entire vertices are never assigned a component.
10. **Take Tarjan's component ids as a free reverse-topological order of the condensation** — reach for it to skip a second topological sort: iterating `c = 0, 1, 2, …` visits every successor before its predecessor.
11. **Take Kosaraju's component ids as a free forward topological order** — the mirror of trick 10; pick whichever direction your DP wants.
12. **Condense, then DP** — reach for it whenever a directed problem has cycles and asks for a maximum/minimum over walks. Cycles are exactly what makes the DP ill-posed; the condensation removes them, and a whole SCC's value is collected at once because inside an SCC you can reach everything.
13. **`max(#sources, #sinks)` edges make a condensation strongly connected** — reach for it for "minimum edges to add so every node reaches every node" (0 if already one SCC).
14. **Encode implications as a graph and read satisfiability off the SCCs** — reach for it when a problem is a conjunction of two-literal constraints ("at most one of A and B", "if A then B"): 2-SAT is `x` and `¬x` in the same SCC.
15. **Recognise a functional graph from the input type** — reach for it when `edges[i]` is a single integer, not a list. The shape is forced: every component is one cycle with trees hanging off it (a "rho").
16. **Walk with a per-walk start stamp** — reach for it in functional graphs to distinguish "I closed a cycle in this walk" from "I ran into an old walk"; the cycle length is `clock - visit_time[v]`, computed in O(1).
17. **Check Euler by degree before you try to build one** — reach for it to fail fast: undirected needs 0 or 2 odd degrees, directed needs `out-in` to be 0 everywhere, or +1 at one vertex and −1 at one other, and in both cases all non-isolated vertices in one component.
18. **Never greedily walk an Euler path** — reach for Hierholzer instead. Greedy dies the moment it takes a pendant edge early, and the failure is silent: it returns a short walk, not an error.
19. **Retire a vertex to the answer only when it has no unused edges, then reverse** — this *is* Hierholzer, stated as a move; the post-order is what makes the splice automatic.
20. **Sort the adjacency descending and `pop()` from the end** — reach for it to get the lexicographically smallest Euler path (LC 332) with no extra machinery.
21. **A "current arc" pointer per vertex (`it[v]`)** — reach for it in Hierholzer *and* in Dinic: it is the same amortisation trick, and without it both degrade to quadratic.
22. **Model "every length-n string over k symbols must appear" as an Euler circuit on (n−1)-grams** — reach for it for de Bruijn sequences (LC 753); vertices are prefixes, edges are symbols.
23. **Build `up[k][v] = up[k-1][up[k-1][v]]`** — reach for it whenever a query is "jump k steps up" or "meet in the middle of a tree", with k or the query count large.
24. **Decompose k into set bits and jump once per bit** — the query half of trick 23; `while k: if k&1: v = up[b][v]`.
25. **For LCA: level the deeper node first, then descend from the top bit taking a jump only when the two targets still differ** — reach for it as the derivation, not the memorised loop: "jump only while it is still *provably safe*" is why the condition is `up[k][u] != up[k][v]`.
26. **Store an aggregate alongside the ancestor** (`max`, `min`, `sum`) in the lifting table — reach for it for "heaviest edge on the path", "minimum capacity on the path" (second-best MST, LC 1697-style questions).
27. **`dist(u,v) = depth[u] + depth[v] - 2*depth[lca]`** — reach for it any time a tree problem needs pairwise distances.
28. **Euler tour + sparse table when queries are O(1)-critical** — reach for it when there are far more queries than nodes; build is the same O(n log n), query drops from log to constant.
29. **0-1 BFS with a deque: `appendleft` for cost 0, `append` for cost 1** — reach for it the instant every edge weight is 0 or 1; it is Dijkstra minus the heap and minus the log factor.
30. **When Dijkstra "seems wrong", add the constraint to the state** — reach for it for "at most k stops", "at most k obstacles removed", "with a full tank of size c". The node is not the state; `(node, resource)` is.
31. **Know *why* plain Dijkstra breaks under a budget**: the cheapest prefix need not be extendable. Reach for this sentence when you must justify the state product in an interview — it is the whole answer.
32. **Bellman–Ford with a snapshot array gives "shortest path using at most k edges" directly** — reach for it as the two-line version of trick 30 when the extra dimension is *edge count*.
33. **Collapse the extra dimension when it is monotone** — reach for it when more budget is never worse: keep `best[v] = max remaining budget seen at v` and prune, turning `V·K` states back into `V`.
34. **Reverse every edge and run one search from the target** — reach for it when many sources share one target ("which nodes can reach t"), instead of one search per source.
35. **Add a super-source / super-sink** — reach for it whenever "any of these starts" or "any of these ends" appears: one extra vertex with zero-weight edges turns k searches into one.
36. **Model "assign each X to at most one Y" as unit-capacity flow** — reach for it for scheduling, seating, pairing; source→X (cap 1), X→Y (cap 1), Y→sink (cap 1), and max flow is the matching size.
37. **Read "minimum number of X that touch every Y" as a min vertex cover, then use König** — reach for it when the "cover" structure is bipartite; min vertex cover = max matching, which you can actually compute.
38. **Maximum independent set in a bipartite graph = `n − max matching`** — the complement of trick 37, and the shape of LC 1349.
39. **Two-colour by a parity you can see** (column parity, `(r+c)%2`, odd/even value) — reach for it to *prove* a conflict graph is bipartite so tricks 37–38 are legal.
40. **Min cut = max flow, and the cut is the residual-reachable set from `s`** — reach for it when the question asks for the *partition*, not the number: run max flow, then one BFS on residual capacities.
41. **Model "either pay A or pay B" as a cut** — reach for it in project-selection / "minimum penalty" problems; the min cut chooses, for each item, which side to sever.
42. **Use Dinic, not Edmonds–Karp, if you write flow at all** — reach for it because the level graph plus current-arc pointers costs ten extra lines and turns O(V·E²) into O(V²·E), and O(E√V) on unit capacities.
43. **Longest path is only tractable on a DAG** — reach for topological DP when a problem says "longest chain/sequence/course plan" *and* you can argue the graph is acyclic; if it might have cycles, condense first (trick 12).
44. **Count paths in a DAG by pushing counts forward in topological order** — reach for it when a problem says "number of ways to reach t"; the recurrence is the same shape as longest path with `+` for `max`.
45. **DAG shortest path handles negative weights in O(V+E)** — reach for it when weights can be negative but the graph is acyclic; Bellman–Ford's O(V·E) is wasted there.
46. **Kahn's queue *is* the DP loop** — reach for it so you never build the order and then iterate it separately: relax edges as you decrement in-degrees.
47. **Second-best MST = min over non-tree edges of `W + w(e) − maxEdgeOnCycle(e)`** — reach for it for "second minimum spanning tree" and for "is this edge in some MST".
48. **MST with a forced edge: union its endpoints first, then run Kruskal normally** — reach for it for LC 1489 and for "must include this road".
49. **MST with a banned edge: skip it and check the DSU still ends with one component** — the other half of LC 1489; disconnection counts as "weight increased".
50. **Boruvka when the edges are implicit** — reach for it when E is astronomically large but "the cheapest edge leaving a set" is computable by some structure (XOR-trie, geometry); it is the only MST algorithm that never needs the edge list.
51. **Make the *state* the vertex** — reach for it whenever a problem describes a configuration and legal moves: lock digits, board permutations, `(cell, keys)`, `(node, fuel)`. "Minimum operations" then means BFS.
52. **Make the *group* the vertex, not the member** — reach for it in LC 815 Bus Routes: nodes are routes, not stops, and the answer counts nodes visited.
53. **Bidirectional BFS when the branching factor is uniform and the target is known** — reach for it when the state space is ~10⁶ and both endpoints are concrete; it halves the exponent.
54. **Hash the state to a canonical string/tuple/int** — reach for it so `seen` is a plain set; a board becomes `"123450"`, a key set becomes a bitmask, a lock becomes 4 digits.
55. **If the "edge" is expensive to enumerate, insert a virtual node** — reach for it when every pair in a group is connected (a bus route, a word pattern like `h*t`): replace the O(k²) clique with k edges through one new node.
56. **Count an operation as a 0-weight edge to make an unweighted search work** — reach for it when some moves are free (LC 1368's "follow the arrow", LC 2290's "walk into an empty cell").
57. **When a graph problem looks impossible, count degrees first** — reach for it as a five-second sanity pass: Euler needs parity, matching is bounded by `min(|L|,|R|)`, a tree has exactly V−1 edges, and a functional graph has exactly V edges.

---

# Part 0 — The DFS timestamp machine

Everything in Patterns 1–4 is this part with a different final comparison. Read it once,
properly, and those four patterns cost you almost nothing.

## 0.1 The DFS tree, and why it explains everything

Run a DFS on a connected undirected graph. The edges split into exactly two kinds:

- **tree edges** — the ones along which the DFS discovered a new vertex;
- **back edges** — the ones connecting a vertex to one of its own DFS *ancestors*.

There is no third kind. That is the fundamental structural fact about undirected DFS, and it
is worth pausing on because every later result is a corollary.

*Why no cross edges?* Suppose the DFS is at `v` and sees an edge to `w`, already visited,
where `w` is neither an ancestor nor a descendant of `v`. Then `w` finished before `v` was
discovered (otherwise `w` would still be on the stack, making it an ancestor). But the edge
`{v,w}` is undirected, so when the DFS was at `w` it saw the edge to `v` — and `v` was still
white, so it would have recursed into `v`, making `v` a descendant of `w`. Contradiction. ∎

So: **in an undirected DFS tree, every non-tree edge points from a vertex straight up to one
of its ancestors.** Every cycle in the graph is therefore "a back edge plus the tree path
that closes it". This is the whole reason `low` works.

In a **directed** graph you get four kinds — tree, back, forward, cross — and that extra
richness is precisely why SCC needs the on-stack flag (§0.4).

```
        0                       tree edges  0-1, 1-2, 2-3, 1-4
       / \                      back edges  3-0  (3 up to ancestor 0)
      1   5                                 4-1  is not drawn; suppose it isn't there
     / \                        bridge      1-4, and 0-5
    2   4                       because 4's subtree can reach no higher than 4 itself
    |
    3---(back)---> 0
```

## 0.2 `tin` and `tout`: the O(1) ancestor test

Stamp two integers on every vertex: `tin[v]` when the DFS enters, `tout[v]` when it leaves.

> **Interval nesting.** `u` is an ancestor of `v` **iff** `tin[u] <= tin[v]` and
> `tout[v] <= tout[u]`. Two vertices are unrelated iff their `[tin, tout]` intervals are
> disjoint. Partial overlap is impossible — the DFS stack is a stack.

That single fact does more work than any other in tree problems: it turns "is `u` an ancestor
of `v`?" from an O(depth) walk into two integer comparisons, and it turns "the subtree of `v`"
into the *contiguous index range* `[tin[v], tout[v]]`, which is why subtree-sum problems
become array problems (trick 2, and file 28).

```python
def dfs_times(n, adj):
    """Iterative DFS producing tin/tout (entry/exit stamps) and the DFS-tree parent."""
    tin = [-1] * n
    tout = [-1] * n
    par = [-1] * n
    timer = 0
    for s in range(n):
        if tin[s] != -1:
            continue
        tin[s] = timer; timer += 1
        stack = [(s, 0)]                       # (vertex, index of next child to try)
        while stack:
            v, i = stack[-1]
            if i < len(adj[v]):
                stack[-1] = (v, i + 1)
                w = adj[v][i]
                if tin[w] == -1:
                    par[w] = v
                    tin[w] = timer; timer += 1
                    stack.append((w, 0))
            else:
                tout[v] = timer; timer += 1
                stack.pop()
    return tin, tout, par


def is_ancestor(tin, tout, u, v):
    return tin[u] <= tin[v] and tout[v] <= tout[u]


def naive_ancestor(par, u, v):                 # walk up from v, the definition
    x = v
    while x != -1:
        if x == u:
            return True
        x = par[x]
    return False


import random
random.seed(1)
for _ in range(400):
    n = random.randint(1, 9)
    edges = {(u, v) for u in range(n) for v in range(n) if u != v and random.random() < 0.35}
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
    tin, tout, par = dfs_times(n, adj)
    for u in range(n):
        for v in range(n):
            assert is_ancestor(tin, tout, u, v) == naive_ancestor(par, u, v), (sorted(edges), u, v)
print("interval-nesting ancestor test == naive parent walk, 400 random digraphs")
```

Note the loop shape: `stack[-1] = (v, i + 1)` *before* descending. This is the exact iterative
transliteration of recursion — the index `i` is the program counter of the `for` loop, saved
across the "call". Every iterative DFS in this file has this shape; learn it once.

## 0.3 Edge classification (directed graphs)

With `tin`/`tout` in hand, every directed edge `(u, v)` is classified in O(1):

| Condition | Kind | Meaning |
|---|---|---|
| `par[v] == u` | tree | the DFS discovered `v` through this edge |
| `u` is an ancestor of `v` (and not the parent) | forward | a shortcut down into your own subtree |
| `v` is an ancestor of `u` | **back** | closes a cycle — *the* signal that a directed graph is cyclic |
| otherwise | cross | into a subtree that already finished |

```python
def dfs_times(n, adj):
    tin = [-1]*n; tout = [-1]*n; par = [-1]*n; timer = 0
    for s in range(n):
        if tin[s] != -1: continue
        tin[s] = timer; timer += 1
        stack = [(s, 0)]
        while stack:
            v, i = stack[-1]
            if i < len(adj[v]):
                stack[-1] = (v, i + 1)
                w = adj[v][i]
                if tin[w] == -1:
                    par[w] = v; tin[w] = timer; timer += 1
                    stack.append((w, 0))
            else:
                tout[v] = timer; timer += 1
                stack.pop()
    return tin, tout, par

def classify(n, adj):
    tin, tout, par = dfs_times(n, adj)
    anc = lambda u, v: tin[u] <= tin[v] and tout[v] <= tout[u]
    out = {}
    for u in range(n):
        for v in adj[u]:
            if par[v] == u:      out[(u, v)] = "tree"
            elif anc(u, v):      out[(u, v)] = "forward"
            elif anc(v, u):      out[(u, v)] = "back"
            else:                out[(u, v)] = "cross"
    return out

adj = [[1, 2], [3], [3], [0]]              # 0->1, 0->2, 1->3, 2->3, 3->0
got = classify(4, adj)
assert got == {(0,1): 'tree', (0,2): 'tree', (1,3): 'tree', (2,3): 'cross', (3,0): 'back'}
print(got)
print("a directed graph has a cycle iff a DFS finds a back edge")
```

`2->3` being a **cross** edge is the thing to stare at. In an undirected graph that edge could
not exist (§0.1). In a directed graph it can, and it means "3's component is already
finished". Cross edges are exactly what the on-stack flag in Tarjan is defending against.

## 0.4 `low[v]`: one definition, three theorems

**Definition (undirected).**

> `low[v] = min( tin[v],
>                tin[w]  for every back edge (v, w),
>                low[c]  for every DFS-tree child c of v )`

In words: *the smallest entry-time reachable from `v`'s subtree using tree edges downward and
at most one back edge upward.* Or, operationally: **how high can `v`'s subtree climb without
walking back through the edge that entered `v`?**

Two details in that definition are load-bearing and are the two things people get wrong:

- **A back edge contributes `tin[w]`, never `low[w]`.** `low[w]` includes escapes available to
  the *whole subtree of `w`*, which may route through vertices that are not below `v`. Using
  it over-reports reachability and silently loses bridges.
- **The edge we came in on is excluded — by identity, not by endpoint.** If `u` and `v` are
  joined by two parallel edges, the second one is a genuine alternative route and must count.
  Skipping "all edges to the parent vertex" throws it away. (Verified counterexample in P1 §6.)

Now the three readings. Let `(u, v)` be a tree edge, `u` the parent.

> **Theorem A (bridges).** `(u, v)` is a bridge **iff** `low[v] > tin[u]`.
>
> **Theorem B (articulation points).** For a non-root `u`, `u` is a cut vertex **iff** some
> tree child `v` has `low[v] >= tin[u]`. For the DFS root, `u` is a cut vertex **iff** it has
> at least two tree children.
>
> **Theorem C (SCC, directed).** With `low` restricted to targets still on the DFS stack,
> `v` is the **root of a strongly connected component** iff `low[v] == tin[v]`.

The difference between A's `>` and B's `>=` is one keystroke and one sentence of meaning:

- A bridge is destroyed by *any* alternative route from `v`'s subtree to `u` or above. A back
  edge landing exactly on `u` (`low[v] == tin[u]`) is such a route. So bridges need **strict**.
- A cut *vertex* is not saved by a route that lands on `u` itself — deleting `u` deletes that
  route too. Only a route to something strictly *above* `u` saves it. So articulation needs
  **non-strict** (`low[v] >= tin[u]` means "cannot escape above `u`").

Say that out loud once and you never have to memorise which is which.

## 0.5 Iterative DFS is not optional in Python

CPython's default recursion limit is 1000, and the C stack will die somewhere around
10⁴–10⁵ frames even if you raise it. A path graph with 10⁵ vertices is a legal input to
LC 1192 and to every SCC problem.

```python
import sys

def rec_dfs(adj, v, seen):
    seen.add(v)
    for w in adj[v]:
        if w not in seen:
            rec_dfs(adj, w, seen)

N = 20000
path = {i: [i + 1] for i in range(N - 1)}
path[N - 1] = []
try:
    rec_dfs(path, 0, set())
    print("recursive DFS survived a path of", N)
except RecursionError:
    print(f"recursive DFS on a path of {N} nodes -> RecursionError "
          f"(default limit {sys.getrecursionlimit()}); a path graph is a legal input")

seen = set(); st = [0]
while st:
    v = st.pop()
    if v in seen:
        continue
    seen.add(v)
    for w in path[v]:
        if w not in seen:
            st.append(w)
assert len(seen) == N
print("iterative DFS handled the same graph fine")
```

`sys.setrecursionlimit(300000)` is a coin flip — it removes Python's guard but not the actual
C stack limit, so you trade a clean `RecursionError` for a segfault. Every DFS in this file is
iterative. The `(vertex, child_index)` stack shape from §0.2 is the one to internalise;
converting a recursive graph algorithm to it is mechanical:

| Recursive | Iterative |
|---|---|
| entering the function | push `(v, 0)`, do the "on entry" work |
| the `for` loop variable | the index stored in the stack frame |
| the recursive call | `stack[-1] = (v, i+1)` then `stack.append((w, 0))` |
| code **after** the recursive call | the `if not advanced` / pop branch, using `stack[-1]` as the parent |
| returning | `stack.pop()`, then apply the child's result to the new top |

The one genuinely awkward row is the fourth: work that happens *after* a recursive call (like
`low[u] = min(low[u], low[v])`) must be done when the **child** pops, reading the parent off
the stack. Every low-link routine below does exactly that.
---

# Pattern 1 — Bridges (critical edges)

## 1. Intuition, no code

A **bridge** is an edge whose removal increases the number of connected components. Cut it and
something falls off.

Run a DFS. Look at a tree edge `u → v`. Everything below `v` was discovered through this edge.
Ask one question: **can anything in `v`'s subtree get back to `u` or higher, without using
this edge?** The only way to do that is a back edge from somewhere in the subtree of `v` to a
proper ancestor of `v`. And "the highest thing my subtree can reach by a back edge" is exactly
what `low[v]` is defined to be.

So the edge is a bridge iff the subtree of `v` is *sealed*: its highest escape is `v` itself.
`low[v] > tin[u]` says exactly that — the best escape is strictly deeper than `u`, i.e. nothing
in the subtree can reach `u` or above except through the edge in question.

Notice what has been avoided: we never remove an edge and recount components. One DFS, one
comparison per tree edge, all bridges. That is the whole trick, and it is why the cost is
Θ(V+E) rather than Θ(E·(V+E)).

## 2. Recognition — how to spot it

Legal when **all** of these hold:

- the graph is **undirected** (in a directed graph "bridge" is not this concept — you want SCCs);
- the question is about **edges**, not vertices ("connection", "cable", "road", "link");
- the question is "which single removal disconnects", or "how many components after removing",
  or "which edges must be kept".

The literal phrases: *critical connection*, *single point of failure*, *if this cable is cut*,
*edges not on any cycle*. That last one is the mathematical characterisation and is often how
the problem is disguised: **an edge is a bridge iff it lies on no cycle.**

**Looks applicable but is not:**

- *"Find the minimum number of edges to remove to disconnect s from t."* That is a **min cut**
  (Pattern 9), not a bridge question. Bridges answer "is one edge enough"; min cut answers
  "how few edges are enough", and the answer can be 5 when there are no bridges at all.
- *"Return any edge that can be removed so the result is a tree"* (LC 684 Redundant
  Connection). That is the opposite: you want an edge **on** a cycle, i.e. a non-bridge, and
  union-find finds it in one pass with no `low` anywhere.
- *"Critical **routers**"* — vertices, so Pattern 2, and the comparison flips to `>=`.

## 3. Minimal template, derived from the invariant

Start from the invariant and let the code fall out.

1. We need `tin[v]` — a counter stamped on entry. One line.
2. We need `low[v]`, defined as the min of three things (§0.4). Initialise `low[v] = tin[v]`
   (the "myself" term), then fold in the other two as they are discovered.
3. **Back edge `(v, w)`**: fold in `tin[w]`. *Not* `low[w]` — `low[w]` summarises escapes from
   `w`'s whole subtree, which is not contained in `v`'s, and `low[v]` is defined as "escapes
   available from **my** subtree". (For the bridge test specifically the substitution turns out
   to be harmless — §6 M2 proves it — but it is wrong for articulation points and wrong in
   Tarjan, so write the definition, not the thing that happens to pass.)
4. **Tree child `c`**: after `c` finishes, fold in `low[c]`. Here `low` *is* correct: `c`'s
   subtree is part of `v`'s subtree, so every escape `c` has, `v` has.
5. **Which edges do we skip?** Exactly one: the edge we entered `v` by. Its target is the
   parent, and it is not an "alternative route" — it is the route under test. We skip it by
   **edge id**, because a *second, parallel* edge to the same parent genuinely is an
   alternative route.
6. **The test.** `low[c] > tin[v]` ⇒ the tree edge `(v, c)` is a bridge (Theorem A). Strict,
   because a back edge landing exactly on `v` (giving `low[c] == tin[v]`) is a real alternative
   route and destroys the bridge.

Nothing here is memorised; every line is one of those six sentences.

```python
def bridges(n, edges):
    """Edge-ids of all bridges of an undirected multigraph. Iterative low-link DFS."""
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i))                       # store the EDGE ID alongside the endpoint
        adj[v].append((u, i))
    tin = [-1] * n
    low = [0] * n
    timer = 0
    out = []
    for s in range(n):                              # the graph need not be connected
        if tin[s] != -1:
            continue
        tin[s] = low[s] = timer; timer += 1         # rule 2: low starts at "myself"
        stack = [(s, -1, 0)]                        # (vertex, entering edge-id, next child index)
        while stack:
            v, pe, i = stack[-1]
            if i < len(adj[v]):
                stack[-1] = (v, pe, i + 1)
                w, eid = adj[v][i]
                if eid == pe:                       # rule 5: skip the ONE edge we came in on
                    continue
                if tin[w] == -1:
                    tin[w] = low[w] = timer; timer += 1
                    stack.append((w, eid, 0))       # descend (the "recursive call")
                else:
                    low[v] = min(low[v], tin[w])    # rule 3: back edge contributes tin
            else:
                stack.pop()                         # v is finished
                if stack:
                    u = stack[-1][0]                # ... so do the parent's post-call work here
                    low[u] = min(low[u], low[v])    # rule 4
                    if low[v] > tin[u]:             # rule 6, Theorem A
                        out.append(pe)
    return out


def bridges_brute(n, edges):
    """Definition: an edge is a bridge iff deleting it raises the component count."""
    def comps(skip):
        par = list(range(n))
        def find(x):
            while par[x] != x:
                par[x] = par[par[x]]; x = par[x]
            return x
        for i, (u, v) in enumerate(edges):
            if i == skip:
                continue
            a, b = find(u), find(v)
            if a != b:
                par[a] = b
        return len({find(x) for x in range(n)})
    base = comps(-1)
    return {i for i in range(len(edges)) if comps(i) > base}


import random
random.seed(7)
for _ in range(3000):
    n = random.randint(1, 8)
    raw = []
    for _ in range(random.randint(0, 12)):
        u, v = random.randrange(n), random.randrange(n)
        if u != v:
            raw.append((u, v))
    simple, seen = [], set()
    for u, v in raw:
        k = (min(u, v), max(u, v))
        if k not in seen:
            seen.add(k); simple.append((u, v))
    assert set(bridges(n, simple)) == bridges_brute(n, simple), (n, simple)
    assert set(bridges(n, raw)) == bridges_brute(n, raw), (n, raw)     # multi-edges too
print("bridges == remove-edge-and-recount on 3000 random graphs (simple and multigraph)")
```

## 4. Worked example — LC 1192 *Critical Connections in a Network*

**a. Problem.** `n` servers numbered `0..n-1` are joined by undirected `connections[i] = [a,b]`
forming a connected network. A *critical connection* is a connection whose removal makes some
server unreachable from some other. Return all critical connections, in any order.
Constraints: `2 <= n <= 10^5`, `n-1 <= connections.length <= 10^5`, **no repeated
connections**, the network is connected.

**Thought process — what actually goes through your head, in order:**

1. *"Removal makes some server unreachable from some other" — that is literally the definition
   of a bridge.* Good, but that recognition alone does not tell me how to compute it, and I
   should not pretend the name is the answer. What the statement really pins down is: the
   graph is **undirected**, **connected**, the objects are **edges**, and `n` and `E` are both
   10⁵ — so an O(E·(V+E)) approach is 10¹⁰ and dead on arrival. The constraints have already
   killed the obvious algorithm before I have written it.
2. *First idea: remove each edge, run a BFS, see if it is still connected.* Correct, trivially.
   O(E) removals × O(V+E) per check = 10⁵ × 2·10⁵ = 2·10¹⁰ operations. That is not slow, that
   is a different order of magnitude from anything that finishes. **Killed by the constraints**,
   not by wrongness — and I want to hold on to it, because it is my brute-force oracle later.
3. *Second idea: an edge is a bridge iff it is on no cycle. So — find all cycles and mark their
   edges.* This is a genuinely tempting wrong turn and it took me a minute to reject. Enumerating
   cycles is exponential (a complete graph on 20 vertices has ~10¹⁷ simple cycles). Even
   "find a cycle basis" is more machinery than I want. What survives from this idea is the
   *characterisation* — "not on any cycle" — which is worth keeping because it suggests I only
   need to know **whether** a cycle covers an edge, never which cycle.
4. *Third idea, and the one that works: exploit the structure of the DFS tree.* In an
   undirected DFS every non-tree edge is a back edge (§0.1). So every cycle is "one back edge
   + the tree path closing it". Therefore a tree edge `(u,v)` is covered by a cycle **iff**
   some back edge jumps from `v`'s subtree to `u` or above. I do not need the cycles — I need
   one number per vertex: *the highest point my subtree can reach*. That is `low`. The cue that
   triggered it: **"is this edge on a cycle" + "the graph is undirected" → DFS tree, because
   undirected DFS has no cross edges and so cycles have exactly one shape.**
5. *Last check before coding:* `n = 10^5` and a path graph is a legal input, so recursion is
   out — the iterative `(vertex, entering-edge, child-index)` stack from §0.5. And
   "no repeated connections" means I *could* skip the parent by vertex; I still skip by edge
   id, because the habit costs nothing and the alternative is a bug I cannot see in testing.

**b. Brute force.** For each of the `E` edges: delete it, BFS/DFS from vertex 0, check all `n`
vertices were reached. **Time O(E·(V+E))** — one traversal per edge; **space O(V+E)** for the
adjacency. At `V = E = 10^5` that is ≈2·10¹⁰ elementary steps: minutes to hours in Python.

**c. The key observation.** Every non-tree edge of an undirected DFS points to an ancestor
(§0.1). Hence a tree edge `(u,v)` lies on a cycle **iff** some vertex in `v`'s subtree has a
back edge to a *proper ancestor of `v`* — i.e. iff the subtree can reach `tin[u]` or lower.
Summarising "the lowest `tin` my subtree can reach" as a single integer `low[v]` makes the
test O(1) and computable during the same DFS that discovers the tree.

**d. Derivation.** `low[v] = min(tin[v], min over back edges (v,w) of tin[w], min over tree
children c of low[c])`. Computed bottom-up during one DFS. Then, by (c), `(u,v)` is a bridge
iff `low[v] > tin[u]`. One DFS, Θ(V+E).

**e. Dry run** on `n = 4`, `connections = [[0,1],[1,2],[2,0],[1,3]]` (edge ids 0,1,2,3).
Adjacency in input order; DFS from 0.

| step | action | stack (v, entering-eid) | `tin` | `low` | note |
|---|---|---|---|---|---|
| 1 | enter 0 | `[(0,-1)]` | `0:0` | `0:0` | timer→1 |
| 2 | 0→1 via e0 | `[(0,-1),(1,0)]` | `1:1` | `1:1` | timer→2 |
| 3 | 1→2 via e1 | `[(0,-1),(1,0),(2,1)]` | `2:2` | `2:2` | timer→3 |
| 4 | 2→0 via e2, 0 visited | same | | `2:0` | back edge → `min(2, tin[0]=0) = 0` |
| 5 | 2 exhausted, pop | `[(0,-1),(1,0)]` | | `1:0` | parent 1 takes `min(1, low[2]=0)=0`; test `low[2]=0 > tin[1]=1`? **no** → e1 not a bridge |
| 6 | 1→3 via e3 | `[(0,-1),(1,0),(3,3)]` | `3:3` | `3:3` | timer→4 |
| 7 | 3 exhausted, pop | `[(0,-1),(1,0)]` | | `1:0` | test `low[3]=3 > tin[1]=1`? **yes** → **e3 = [1,3] is a bridge** |
| 8 | 1 exhausted, pop | `[(0,-1)]` | | `0:0` | test `low[1]=0 > tin[0]=0`? **no** → e0 not a bridge |
| 9 | 0 exhausted, pop | `[]` | | | done |

Answer `[[1,3]]`. Note step 4: the back edge used `tin[0]`, and that single `0` propagated up
through steps 5 and 8, correctly clearing both triangle edges.

**f. Code.**

```python
def criticalConnections(n, connections):
    """LC 1192. Iterative low-link DFS; O(V+E)."""
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(connections):
        adj[u].append((v, i)); adj[v].append((u, i))
    tin = [-1] * n
    low = [0] * n
    timer = 0
    out = []
    tin[0] = low[0] = timer; timer += 1
    stack = [(0, -1, 0)]                      # the graph is guaranteed connected
    while stack:
        v, pe, i = stack[-1]
        if i < len(adj[v]):
            stack[-1] = (v, pe, i + 1)
            w, eid = adj[v][i]
            if eid == pe:
                continue
            if tin[w] == -1:
                tin[w] = low[w] = timer; timer += 1
                stack.append((w, eid, 0))
            else:
                low[v] = min(low[v], tin[w])
        else:
            stack.pop()
            if stack:
                u = stack[-1][0]
                low[u] = min(low[u], low[v])
                if low[v] > tin[u]:
                    out.append(connections[pe])
    return out


r = criticalConnections(4, [[0, 1], [1, 2], [2, 0], [1, 3]])
assert sorted(map(sorted, r)) == [[1, 3]], r
assert criticalConnections(2, [[0, 1]]) == [[0, 1]]

# a chain of triangles: only the two connecting edges are critical
conns = [[0,1],[1,2],[2,0], [2,3], [3,4],[4,5],[5,3], [5,6]]
assert sorted(map(sorted, criticalConnections(7, conns))) == [[2,3],[5,6]]

# a 10^5-node path: every edge is a bridge, and recursion would die here
N = 100000
path = [[i, i + 1] for i in range(N - 1)]
assert len(criticalConnections(N, path)) == N - 1
print("LC 1192 ok, including a 100000-node path (iterative DFS, no RecursionError)")
```

**g. Complexity.** **Time Θ(V+E)** — the DFS pushes each vertex exactly once and each
adjacency entry is examined exactly once, and there are `2E` adjacency entries; the bridge test
is O(1) per popped vertex. **Space Θ(V+E)** — the adjacency lists are `2E` pairs, and the
explicit stack holds at most `V` frames (a path graph attains it).

## 5. Correctness / invariant proof

**Claim.** After the DFS pops `v`, `low[v] = min{ tin[x] : x is v, or x is the target of a back
edge from some vertex in the subtree of v }`.

*Proof by induction on the pop order (children pop before parents).* `low[v]` is initialised to
`tin[v]`. Every back edge out of `v` folds in its `tin` when scanned. Every tree child `c` folds
in `low[c]` when `c` pops, and by the induction hypothesis `low[c]` is exactly the claimed
minimum over `c`'s subtree — whose union over children, plus `v` itself, is `v`'s subtree. No
other value is ever folded in. ∎

**Theorem A.** Tree edge `(u,v)` (`u` the parent) is a bridge **iff** `low[v] > tin[u]`.

*(⇐)* Suppose `low[v] > tin[u]`. Delete `(u,v)` and suppose some path `P` still joins `v` to
`u`. `P` must leave the subtree of `v` at some point, via an edge `(x, y)` with `x` in the
subtree and `y` outside. In an undirected DFS every non-tree edge is a back edge, so `y` is an
ancestor of `x`; since `y` is outside `v`'s subtree, `y` is a proper ancestor of `v`, i.e.
`tin[y] <= tin[u]`. But then `low[v] <= tin[y] <= tin[u]`, contradiction. So no such path
exists and the edge is a bridge.

*(⇒)* Suppose `low[v] <= tin[u]`. Then some vertex `x` in `v`'s subtree has a back edge to a
vertex `y` with `tin[y] <= tin[u]`, so `y` is `u` or a proper ancestor of `u`. Then
`v ⇝ x` (tree path down), `x → y` (back edge), `y ⇝ u` (tree path down) is a route from `v` to
`u` avoiding the edge `(u,v)`, so it is not a bridge. ∎

**Non-tree edges are never bridges**, and the algorithm never reports them: a back edge lies on
the cycle formed with the tree path it closes.

## 6. Common mistakes, with counterexamples

**M1 — skipping the parent by vertex instead of by edge id.**

```python
def bridges_by_edge_id(n, edges):
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    tin = [-1]*n; low = [0]*n; timer = 0; out = []
    for s in range(n):
        if tin[s] != -1: continue
        tin[s] = low[s] = timer; timer += 1
        stack = [(s, -1, 0)]
        while stack:
            v, pe, i = stack[-1]
            if i < len(adj[v]):
                stack[-1] = (v, pe, i + 1)
                w, eid = adj[v][i]
                if eid == pe: continue
                if tin[w] == -1:
                    tin[w] = low[w] = timer; timer += 1
                    stack.append((w, eid, 0))
                else:
                    low[v] = min(low[v], tin[w])
            else:
                stack.pop()
                if stack:
                    u = stack[-1][0]
                    low[u] = min(low[u], low[v])
                    if low[v] > tin[u]: out.append(pe)
    return out


def bridges_by_parent_vertex(n, edges):
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    tin = [-1]*n; low = [0]*n; timer = 0; out = []
    for s in range(n):
        if tin[s] != -1: continue
        tin[s] = low[s] = timer; timer += 1
        stack = [(s, -1, -1, 0)]
        while stack:
            v, p, pe, i = stack[-1]
            if i < len(adj[v]):
                stack[-1] = (v, p, pe, i + 1)
                w, eid = adj[v][i]
                if w == p:                     # BUG: skips EVERY edge back to the parent
                    continue
                if tin[w] == -1:
                    tin[w] = low[w] = timer; timer += 1
                    stack.append((w, v, eid, 0))
                else:
                    low[v] = min(low[v], tin[w])
            else:
                stack.pop()
                if stack:
                    u = stack[-1][0]
                    low[u] = min(low[u], low[v])
                    if low[v] > tin[u]: out.append(pe)
    return out


E = [(0, 1), (0, 1)]                      # two parallel cables between the same pair
print("edges", E, "-> correct:", bridges_by_edge_id(2, E),
      "  parent-by-vertex:", bridges_by_parent_vertex(2, E))
assert bridges_by_edge_id(2, E) == []          # cutting either one leaves the other
assert bridges_by_parent_vertex(2, E) == [0]   # WRONG: reports edge 0 as critical
```

Input: two vertices joined by two parallel edges. Correct output `[]` (cut one cable, the other
still connects them). Buggy output `[0]`. LC 1192 forbids duplicates so it passes there — and
then the identical code fails on the first Codeforces problem with multi-edges.

**M2 — folding `low[w]` instead of `tin[w]` on a back edge.** This one deserves care, because
the honest answer is more interesting than "it breaks":

> For **bridges**, substituting `low[w]` for `tin[w]` on a back edge is **provably harmless**.
> For **articulation points** it is **wrong** (Pattern 2 §6 M1 has the counterexample), and in
> Tarjan's SCC on a directed graph it is wrong for a different reason (Pattern 3 §6).

*Why bridges survive it.* The substitution can only *lower* `low[v]`, so it could only make the
algorithm **miss** a bridge — it can never invent one. Suppose the true `low[v] > tin[u]` (a real
bridge) and the buggy version folds in some `low[w]` from a back edge `(x, w)` with `x` in `v`'s
subtree. Two cases. If `tin[w] <= tin[u]`, then the *correct* `low[v] <= tin[w] <= tin[u]`,
contradicting "true bridge". So `tin[w] > tin[u]`, meaning `w` sits strictly below `u` on the
tree path — i.e. `w` is inside `v`'s subtree. But then everything `low[w]` summarises is also
inside `v`'s subtree, so `low[w] >= ` the correct `low[v] > tin[u]`, and the fold changes
nothing about the comparison. ∎

```python
def bridges_v(n, edges, use_low):
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    tin = [-1]*n; low = [0]*n; timer = 0; out = []
    for s in range(n):
        if tin[s] != -1: continue
        tin[s] = low[s] = timer; timer += 1
        stack = [(s, -1, 0)]
        while stack:
            v, pe, i = stack[-1]
            if i < len(adj[v]):
                stack[-1] = (v, pe, i+1)
                w, eid = adj[v][i]
                if eid == pe: continue
                if tin[w] == -1:
                    tin[w] = low[w] = timer; timer += 1
                    stack.append((w, eid, 0))
                else:
                    low[v] = min(low[v], low[w] if use_low else tin[w])
            else:
                stack.pop()
                if stack:
                    u = stack[-1][0]
                    low[u] = min(low[u], low[v])
                    if low[v] > tin[u]: out.append(pe)
    return sorted(out)


import random
random.seed(2)
diff = 0
for _ in range(200000):
    n = random.randint(2, 8)
    pool = [(u, v) for u in range(n) for v in range(u+1, n)]
    random.shuffle(pool)
    edges = pool[:random.randint(1, len(pool))]
    edges = [(u, v) if random.random() < 0.5 else (v, u) for u, v in edges]
    if bridges_v(n, edges, False) != bridges_v(n, edges, True):
        diff += 1
        print("bridge difference:", n, edges); break
print("bridge results with low-on-back-edge vs tin-on-back-edge: differences in 200000 graphs =", diff)
assert diff == 0

# the SAME substitution, same graph, the articulation test instead -- see Pattern 2 mistake M1
bowtie = [(0,1),(1,2),(2,0),(1,3),(3,4),(4,1)]      # two triangles sharing vertex 1
print("bowtie bridges (both variants agree):", bridges_v(5, bowtie, False), bridges_v(5, bowtie, True))
```

Write `tin` anyway. Not because the bridge code needs it, but because you will copy this DFS
into the articulation version and into Tarjan, where the same line is the difference between
right and wrong. The habit is what you are protecting.

**M3 — forgetting that the graph may be disconnected.** If the outer `for s in range(n)` loop
is dropped and you just DFS from 0, every edge in every other component is missed. LC 1192
guarantees connectivity; almost nothing else does.

**M4 — recursion.** `RecursionError` on a 10⁵-node path (§0.5). This is the single most common
reason a correct LC 1192 solution fails in Python.

## 7. Interview variations

- **"How many components after removing edge e, for many queries e?"** — Precompute bridges.
  The answer is `base + 1` if `e` is a bridge, else `base`. O(V+E) once, O(1) per query.
- **"Contract the graph so it has no bridges."** — Compute bridges, remove them, take connected
  components: those are the **2-edge-connected components**. Contracting each to a single node
  produces the **bridge tree** (a forest in general), whose edges are exactly the bridges.
- **"Add the minimum number of edges so the graph has no bridges."** — Build the bridge tree,
  count its leaves `L`; the answer is `ceil(L/2)`. (Pair leaves across the tree; each new edge
  kills two leaves.) This is Codeforces 118E / "Road Construction"-shaped.
- **"Which edges are on **every** path from s to t?"** — Those are the bridges of the graph
  restricted to the s-t 2-edge-connected structure; concretely: the bridges that lie on the
  s→t path in the bridge tree.
- **Directed graphs.** There is no bridge concept; the analogue is "an edge whose removal
  increases the number of SCCs", and it is answered by Pattern 3.

Here is 2-edge-connected components, since it is three extra lines and comes up constantly:

```python
def two_edge_components(n, edges):
    """Delete the bridges, then take connected components. O(V+E)."""
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    tin = [-1]*n; low = [0]*n; timer = 0; bridge = set()
    for s in range(n):
        if tin[s] != -1: continue
        tin[s] = low[s] = timer; timer += 1
        stack = [(s, -1, 0)]
        while stack:
            v, pe, i = stack[-1]
            if i < len(adj[v]):
                stack[-1] = (v, pe, i + 1)
                w, eid = adj[v][i]
                if eid == pe: continue
                if tin[w] == -1:
                    tin[w] = low[w] = timer; timer += 1
                    stack.append((w, eid, 0))
                else:
                    low[v] = min(low[v], tin[w])
            else:
                stack.pop()
                if stack:
                    u = stack[-1][0]
                    low[u] = min(low[u], low[v])
                    if low[v] > tin[u]:
                        bridge.add(pe)
    comp = [-1]*n; c = 0
    for s in range(n):
        if comp[s] != -1: continue
        comp[s] = c; st = [s]
        while st:
            x = st.pop()
            for y, eid in adj[x]:
                if eid not in bridge and comp[y] == -1:
                    comp[y] = c; st.append(y)
        c += 1
    return c, comp


def two_edge_brute(n, edges):
    """u ~ v iff they stay connected after deleting ANY single edge."""
    def connected(skip, a, b):
        adj = [[] for _ in range(n)]
        for i, (u, v) in enumerate(edges):
            if i == skip: continue
            adj[u].append(v); adj[v].append(u)
        seen = {a}; st = [a]
        while st:
            x = st.pop()
            for y in adj[x]:
                if y not in seen: seen.add(y); st.append(y)
        return b in seen
    par = list(range(n))
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for a in range(n):
        for b in range(a+1, n):
            if all(connected(i, a, b) for i in range(-1, len(edges))):
                pa, pb = find(a), find(b)
                if pa != pb: par[pa] = pb
    groups = {}
    for v in range(n):
        groups.setdefault(find(v), set()).add(v)
    return {frozenset(s) for s in groups.values()}


import random
random.seed(93)
for _ in range(800):
    n = random.randint(1, 6)
    pool = [(u, v) for u in range(n) for v in range(u+1, n)]
    random.shuffle(pool)
    edges = pool[:random.randint(0, len(pool))]
    c, comp = two_edge_components(n, edges)
    d = {}
    for v in range(n):
        d.setdefault(comp[v], set()).add(v)
    assert {frozenset(s) for s in d.values()} == two_edge_brute(n, edges), (n, edges)
print("2-edge-connected components == 'survive any single edge deletion' classes, 800 graphs")
```

## 8. Practice problems — NO solutions

**Entry ticket** (do these before reading)
- 547. Number of Provinces
- 684. Redundant Connection
- 1319. Number of Operations to Make Network Connected

**Core**
- 1192. Critical Connections in a Network
- 1568. Minimum Number of Days to Disconnect Island
- 928. Minimize Malware Spread II
- 2685. Count the Number of Complete Components

**Stretch**
- 1489. Find Critical and Pseudo-Critical Edges in Minimum Spanning Tree
- Codeforces 118E. Bertown Roads (orient every edge so the result is strongly connected — possible iff there are no bridges)
- Codeforces 25D. Roads not only in Berland
- SPOJ SUBMERGE (count components after removing each articulation point)

---

# Pattern 2 — Articulation points and biconnected components

## 1. Intuition, no code

An **articulation point** (cut vertex) is a vertex whose removal — together with all its
incident edges — increases the number of connected components.

Same DFS, same `low`, one changed comparison, plus one special case.

Take a non-root vertex `u` with a tree child `v`. Deleting `u` isolates `v`'s subtree **unless**
something in that subtree has a back edge to a *proper ancestor of `u`*. A back edge landing on
`u` itself does not help — we deleted `u`. So the subtree is stranded iff its highest reach is
`u` or lower: `low[v] >= tin[u]`. Compare with the bridge test `low[v] > tin[u]`: the bridge
survives if you can reach `u`, the vertex does not. **That one keystroke is the entire
difference, and it has a one-sentence reason.**

The **root** of the DFS tree has no ancestors, so that argument says nothing about it. Reason
directly instead: deleting the root splits the graph iff its subtrees cannot reach each other,
and since every non-tree edge is a back edge (§0.1), no edge ever joins two different root
subtrees. Hence: **the root is a cut vertex iff it has ≥ 2 tree children.**

A **biconnected component** (block) is a maximal set of edges any two of which lie on a common
simple cycle. Blocks partition the *edges* (not the vertices — cut vertices belong to several
blocks). They are obtained from the very same DFS by keeping a stack of *edges* and popping a
block every time the articulation test fires.

## 2. Recognition — how to spot it

Legal when the graph is **undirected** and the question is about **vertices**: "server",
"router", "city", "person" whose removal disconnects. Phrases: *single point of failure*
(vertex flavour), *critical router*, *if this city is flooded*, *the network survives any one
node failure* (= 2-vertex-connected = no articulation points).

Blocks specifically: *"maximal groups where every two edges lie on a common cycle"*, *"the
graph of blocks and cut vertices"* (block-cut tree), *"how many components appear if I remove
vertex v"* for many `v` — the answer is `(number of children c with low[c] >= tin[v]) + 1` for
non-roots.

**Looks applicable but is not:**

- LC 1568 *Minimum Number of Days to Disconnect Island* looks like a pure articulation-point
  problem, and articulation points **do** answer "is one day enough". But the full answer needs
  two more facts the DFS does not give you: a single-cell island is disconnected by removing it
  (0 islands ≠ 1), and the answer is never more than 2. Reaching for the algorithm without those
  gives a wrong answer on `[[1,1]]`. Worked below.
- *"Remove the minimum number of vertices to separate s from t"* is **vertex min cut**, i.e.
  max flow on a split-vertex network (Pattern 9). Articulation points only tell you whether the
  answer is 1.
- *"Which node, if removed, minimises the spread of malware"* (LC 924/928) uses components and
  union-find with a twist; articulation points are a red herring in 924 and genuinely useful in
  928, so read which one you have.

## 3. Minimal template, derived from the invariant

Everything from Pattern 1 §3 carries over unchanged (`tin`, `low`, back edges use `tin`, skip
the entering edge by id). Two edits:

7. **The comparison becomes `>=`.** Derivation, not memory: deleting `u` also deletes back
   edges *into* `u`, so only an escape strictly above `u` saves the child's subtree.
8. **The root gets its own rule.** The `>=` test is vacuously satisfiable at the root
   (`tin[root] = 0` and `low[c] >= 0` always), so applying it there flags every root. Count
   tree children of the root instead, and flag it iff there are ≥ 2.

```python
def articulation_points(n, edges):
    """Cut vertices of an undirected multigraph. O(V+E)."""
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    tin = [-1] * n
    low = [0] * n
    timer = 0
    cut = set()
    for s in range(n):
        if tin[s] != -1:
            continue
        root_kids = 0                                   # edit 8: the root's own counter
        tin[s] = low[s] = timer; timer += 1
        stack = [(s, -1, 0)]
        while stack:
            v, pe, i = stack[-1]
            if i < len(adj[v]):
                stack[-1] = (v, pe, i + 1)
                w, eid = adj[v][i]
                if eid == pe:
                    continue
                if tin[w] == -1:
                    if v == s:
                        root_kids += 1                  # a tree child of the ROOT
                    tin[w] = low[w] = timer; timer += 1
                    stack.append((w, eid, 0))
                else:
                    low[v] = min(low[v], tin[w])
            else:
                stack.pop()
                if stack:
                    u = stack[-1][0]
                    low[u] = min(low[u], low[v])
                    if u != s and low[v] >= tin[u]:     # edit 7: >=, and NOT for the root
                        cut.add(u)
        if root_kids >= 2:                              # edit 8
            cut.add(s)
    return cut


from collections import defaultdict

def articulation_brute(n, edges):
    def comps(skip_v):
        adj = defaultdict(list)
        for u, v in edges:
            if u != skip_v and v != skip_v:
                adj[u].append(v); adj[v].append(u)
        seen, c = set(), 0
        for s in range(n):
            if s == skip_v or s in seen:
                continue
            c += 1
            st = [s]; seen.add(s)
            while st:
                x = st.pop()
                for y in adj[x]:
                    if y not in seen:
                        seen.add(y); st.append(y)
        return c
    # deleting v turns v's component into k pieces, so the new count is base - 1 + k.
    # v is a cut vertex iff k >= 2, i.e. iff the new count EXCEEDS base.
    base = comps(-1)
    return {v for v in range(n) if comps(v) > base}


import random
random.seed(7)
for _ in range(3000):
    n = random.randint(1, 8)
    raw = []
    for _ in range(random.randint(0, 12)):
        u, v = random.randrange(n), random.randrange(n)
        if u != v:
            raw.append((u, v))
    assert articulation_points(n, raw) == articulation_brute(n, raw), (n, raw)
print("articulation points == remove-vertex-and-recount on 3000 random multigraphs")
```

Note the brute force's off-by-one: `comps(v) > base`, not `> base - 1`. Deleting a vertex always
removes it from the count of components, so a *degree-1* vertex leaves the count unchanged.
Getting the oracle wrong is how you "prove" a correct algorithm broken.

## 4. Worked example — LC 1568 *Minimum Number of Days to Disconnect Island*

**a. Problem.** A binary `m × n` grid; `1` is land, `0` is water. An *island* is a
4-directionally connected group of `1`s. The grid is *connected* iff it has **exactly one**
island. In one day you may turn any single land cell into water. Return the minimum number of
days to make the grid **not** connected (0 islands, or ≥ 2). Constraints:
`1 <= m, n <= 30`, `grid[i][j]` is 0 or 1.

**Thought process — what actually goes through your head, in order:**

1. *"Turn a cell into water so the island splits" — that is a vertex deletion, so my first
   instinct is articulation points.* Right instinct, and I write down the mapping: vertices are
   land cells, edges join 4-adjacent land cells. But before I run with it I check the actual
   question: it asks for a **number of days**, not for the set of cut vertices. So the algorithm
   is at best a subroutine.
2. *First idea: just find articulation points, answer 1 if any exist, else… what?* This is where
   the first idea dies. I have no bound on the "else" branch. Could the answer be 3? 7? If I
   cannot bound it, I have no algorithm at all, only half of one. **Killed by not being an
   algorithm**, which is a more common failure mode than being wrong.
3. *So: how large can the answer be?* Take any land cell on the boundary of the island — say
   the leftmost cell of the topmost land row. It has at most 2 land neighbours (nothing above,
   nothing to the left). Delete those ≤2 neighbours and the cell is isolated: either the island
   has split (≥2 islands) or the cell was the whole island (0 islands). Either way the grid is
   disconnected. **The answer is always 0, 1, or 2.** Now I have an algorithm: check 0, check 1,
   else 2.
4. *Second idea, now checkable: 0 if the island count is already ≠ 1; 1 if some single deletion
   makes it ≠ 1; else 2.* And "some single deletion" is exactly `m·n` flood fills, which at
   30×30 = 900 cells × 900 per fill = 810 000 steps — trivially fast. I do not even need the
   articulation-point machinery.
5. *So when is the fancy version worth it?* If the grid were 10⁵ × 10⁵ (it is not), the
   `O((mn)²)` re-fill would die and the articulation version is `O(mn)`. I code the simple one
   for the submission and the articulation one to prove I know the connection — **and** because
   comparing them is how I check my own answer. The cue that made me distrust the pure
   articulation answer: *the special cases at the bottom of the size range.* A 1-cell island has
   no articulation point but the answer is 1 (delete it → 0 islands ≠ 1). A 2-cell island has no
   articulation point and the answer is 2. Those two rows are the whole trap.

**b. Brute force.** Count islands. If ≠ 1 → 0. Else for each land cell, delete it, recount; if
≠ 1 → 1. Else try all pairs of land cells → 2. **Time O((mn)³)** in the worst case (the pair
loop is `O((mn)²)` deletions × `O(mn)` per count = 900² × 900 ≈ 7·10⁸) — too slow, and it is the
pair loop that is unnecessary.

**c. The key observation.** *The answer never exceeds 2*, by the corner argument in step 3. So
the pair loop can be replaced by the constant `2`, dropping the cost to `O((mn)²)`. And if you
want `O(mn)`: "some single deletion works" is exactly "the land graph has an articulation point,
**or** the island is a single cell".

**d. Derivation.** From (c): answer ∈ {0, 1, 2}; test 0 by one flood fill, test 1 by `mn` flood
fills (or one articulation-point DFS), else 2.

**e. Dry run** on `grid = [[0,1,1,0],[0,1,1,0],[0,0,0,0]]`.

| step | action | islands | conclusion |
|---|---|---|---|
| 0 | count islands | 1 | not already disconnected → answer ≠ 0 |
| 1 | delete (0,1) | 1 (an L of 3 cells) | still connected |
| 2 | delete (0,2) | 1 | still connected |
| 3 | delete (1,1) | 1 | still connected |
| 4 | delete (1,2) | 1 | still connected |
| 5 | no single cell worked | — | **answer 2** |

And on `grid = [[1,1]]`: 1 island; delete either cell → 1 island (still "connected"); so 2. The
land graph is a single edge, which has **no** articulation point — this is the input that kills
the naive "answer = 1 iff a cut vertex exists".

**f. Code.**

```python
def count_islands(grid):
    m, n = len(grid), len(grid[0])
    seen = [[False]*n for _ in range(m)]
    c = 0
    for r in range(m):
        for k in range(n):
            if grid[r][k] == 1 and not seen[r][k]:
                c += 1
                st = [(r, k)]; seen[r][k] = True
                while st:
                    a, b = st.pop()
                    for da, db in ((0,1),(0,-1),(1,0),(-1,0)):
                        na, nb = a+da, b+db
                        if 0 <= na < m and 0 <= nb < n and grid[na][nb] == 1 and not seen[na][nb]:
                            seen[na][nb] = True; st.append((na, nb))
    return c


def minDays(grid):
    """LC 1568. The answer is always 0, 1 or 2."""
    m, n = len(grid), len(grid[0])
    if count_islands(grid) != 1:
        return 0
    for r in range(m):
        for c in range(n):
            if grid[r][c] == 1:
                grid[r][c] = 0
                if count_islands(grid) != 1:
                    grid[r][c] = 1
                    return 1
                grid[r][c] = 1
    return 2


def minDays_articulation(grid):
    """O(m*n): one day is enough iff the land graph has a cut vertex, or the island is 1 cell."""
    m, n = len(grid), len(grid[0])
    if count_islands(grid) != 1:
        return 0
    cells = [(r, c) for r in range(m) for c in range(n) if grid[r][c] == 1]
    if len(cells) == 1:
        return 1                                   # delete it -> 0 islands, which is != 1
    idx = {p: i for i, p in enumerate(cells)}
    N = len(cells)
    edges = []
    for (r, c) in cells:
        for dr, dc in ((0, 1), (1, 0)):            # each adjacency once
            q = (r + dr, c + dc)
            if q in idx:
                edges.append((idx[(r, c)], idx[q]))
    adj = [[] for _ in range(N)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    tin = [-1]*N; low = [0]*N; timer = 0
    cut = False; root_kids = 0
    tin[0] = low[0] = timer; timer += 1
    stack = [(0, -1, 0)]
    while stack:
        v, pe, i = stack[-1]
        if i < len(adj[v]):
            stack[-1] = (v, pe, i + 1)
            w, eid = adj[v][i]
            if eid == pe: continue
            if tin[w] == -1:
                if v == 0: root_kids += 1
                tin[w] = low[w] = timer; timer += 1
                stack.append((w, eid, 0))
            else:
                low[v] = min(low[v], tin[w])
        else:
            stack.pop()
            if stack:
                u = stack[-1][0]
                low[u] = min(low[u], low[v])
                if u != 0 and low[v] >= tin[u]:
                    cut = True
    if root_kids >= 2:
        cut = True
    return 1 if cut else 2


assert minDays([[0,1,1,0],[0,1,1,0],[0,0,0,0]]) == 2
assert minDays([[1,1]]) == 2
assert minDays_articulation([[1,1]]) == 2          # no cut vertex, yet the answer is 2
assert minDays([[1]]) == 1 and minDays_articulation([[1]]) == 1

from itertools import combinations
import random
random.seed(97)
for _ in range(3000):
    m = random.randint(1, 4); n = random.randint(1, 4)
    g = [[random.randint(0, 1) for _ in range(n)] for _ in range(m)]
    a = minDays([row[:] for row in g])
    b = minDays_articulation([row[:] for row in g])
    assert a == b, (g, a, b)
    if a == 2:                                     # verify the "2 always suffices" claim
        land = [(r, c) for r in range(m) for c in range(n) if g[r][c] == 1]
        ok = False
        for p, q in combinations(land, 2):
            h = [row[:] for row in g]
            h[p[0]][p[1]] = 0; h[q[0]][q[1]] = 0
            if count_islands(h) != 1:
                ok = True; break
        assert ok, g
print("LC 1568: cell-removal == articulation-point version on 3000 grids, and 2 always suffices")
```

**g. Complexity.** `minDays`: **Time O((mn)²)** — up to `mn` candidate deletions, each followed
by an `O(mn)` flood fill; **space O(mn)** for the `seen` grid. `minDays_articulation`:
**Time O(mn)** — one flood fill plus one low-link DFS over a graph with `mn` vertices and
`< 2mn` edges; **space O(mn)**.

## 5. Correctness / invariant proof

**Theorem B (non-root).** For a non-root `u`, `u` is a cut vertex **iff** some tree child `v`
has `low[v] >= tin[u]`.

*(⇐)* Let `low[v] >= tin[u]`. Delete `u`. Claim: no vertex of `v`'s subtree reaches `u`'s
parent. Any path out of the subtree uses a non-tree edge `(x,y)` with `x` inside; being a back
edge, `y` is a proper ancestor of `x`, and being outside the subtree, `y` is a proper ancestor
of `v`, so `tin[y] <= tin[u]`, hence `low[v] <= tin[y] <= tin[u]`. Combined with the hypothesis,
`tin[y] = tin[u]`, i.e. `y = u` — which we deleted. So the subtree is stranded and `u` is a cut
vertex.

*(⇒)* Suppose every tree child `v` has `low[v] < tin[u]`. Then every child's subtree has a back
edge to a proper ancestor of `u`, so after deleting `u` each subtree still connects to the part
of the tree above `u`, which is connected among itself (tree path avoiding `u`, since `u` is not
an ancestor of its own ancestors). Hence the component count does not rise. ∎

**Theorem B (root).** The root `s` is a cut vertex **iff** it has ≥ 2 tree children.

*Proof.* No edge joins two distinct root subtrees: such an edge would be a cross edge, which
undirected DFS does not produce (§0.1) — the second endpoint would have been discovered from
the first. So deleting `s` leaves each root subtree as its own component: 1 child ⇒ 1 component
(no change), ≥2 children ⇒ ≥2 components (increase). ∎

**Number of components after deleting `v`** — a useful corollary: for a non-root `v`,
`1 + #{children c : low[c] >= tin[v]}`; for the root, `#children`. (Counting within `v`'s own
original component.)

**Blocks partition the edges.** Every edge is pushed on the edge stack exactly once (tree edges
on descent, back edges when first scanned in the "upward" direction), and popped exactly once,
when the nearest enclosing articulation test fires. The set popped at cut vertex `u` for child
`v` is precisely the edges of the subtree of `v` plus `(u,v)`, which is a maximal 2-connected
edge set.

## 6. Common mistakes, with counterexamples

**M1 — `low[w]` instead of `tin[w]` on a back edge.** Harmless for bridges (Pattern 1 §6 M2),
**wrong here**, and the smallest counterexample is a bowtie.

```python
def art_v(n, edges, use_low):
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    tin = [-1]*n; low = [0]*n; timer = 0; cut = set()
    for s in range(n):
        if tin[s] != -1: continue
        rk = 0
        tin[s] = low[s] = timer; timer += 1
        stack = [(s, -1, 0)]
        while stack:
            v, pe, i = stack[-1]
            if i < len(adj[v]):
                stack[-1] = (v, pe, i + 1)
                w, eid = adj[v][i]
                if eid == pe: continue
                if tin[w] == -1:
                    if v == s: rk += 1
                    tin[w] = low[w] = timer; timer += 1
                    stack.append((w, eid, 0))
                else:
                    low[v] = min(low[v], low[w] if use_low else tin[w])
            else:
                stack.pop()
                if stack:
                    u = stack[-1][0]
                    low[u] = min(low[u], low[v])
                    if u != s and low[v] >= tin[u]: cut.add(u)
        if rk >= 2: cut.add(s)
    return cut, low


# bowtie: triangle 0-1-2 and triangle 1-3-4, sharing ONLY vertex 1
bowtie = [(0,1), (1,2), (2,0), (1,3), (3,4), (4,1)]
print("tin version:", art_v(5, bowtie, False)[0], " low array", art_v(5, bowtie, False)[1])
print("low version:", art_v(5, bowtie, True)[0],  " low array", art_v(5, bowtie, True)[1])
assert art_v(5, bowtie, False)[0] == {1}
assert art_v(5, bowtie, True)[0] == set()          # WRONG: misses the only cut vertex

from collections import defaultdict
def art_brute(n, edges):
    def comps(skip):
        a = defaultdict(list)
        for u, v in edges:
            if u != skip and v != skip: a[u].append(v); a[v].append(u)
        seen, c = set(), 0
        for s in range(n):
            if s == skip or s in seen: continue
            c += 1; st = [s]; seen.add(s)
            while st:
                x = st.pop()
                for y in a[x]:
                    if y not in seen: seen.add(y); st.append(y)
        return c
    base = comps(-1)
    return {v for v in range(n) if comps(v) > base}
assert art_brute(5, bowtie) == {1}
print("truth (remove-vertex-and-recount):", art_brute(5, bowtie))
```

Input: the bowtie. Correct output `{1}`; the `low`-on-back-edge version outputs `{}`.

**The mechanism, exactly.** DFS from 0: `tin = [0,1,2,3,4]` for vertices `0,1,2,3,4`. Inside the
first triangle, `2` has a back edge to `0`, so `low[2] = 0`, which propagates up to
`low[1] = 0` — **`low[1]` is now below `tin[1]`**. Then the DFS descends into the second
triangle, and `4` has a back edge landing exactly on `1`. The correct fold takes `tin[1] = 1`,
giving `low[4] = 1`, then `low[3] = 1`, and the test `low[3] >= tin[1]` is `1 >= 1` ✓ — vertex 1
is a cut vertex. The buggy fold takes the already-lowered `low[1] = 0`, giving `low[3] = 0`, and
`0 >= 1` ✗ — missed.

That is the general shape: **the bug bites exactly when a back edge lands *on* `u` itself while
`low[u]` has already been dragged below `tin[u]` by an earlier child of `u`.** Bridges use the
strict test and never look at "lands exactly on `u`", which is why they escape.

**M2 — applying the non-root `>=` rule to the root.**

```python
def art_ok(n, edges):
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    tin = [-1]*n; low = [0]*n; timer = 0; cut = set()
    for s in range(n):
        if tin[s] != -1: continue
        rk = 0
        tin[s] = low[s] = timer; timer += 1
        stack = [(s, -1, 0)]
        while stack:
            v, pe, i = stack[-1]
            if i < len(adj[v]):
                stack[-1] = (v, pe, i+1)
                w, eid = adj[v][i]
                if eid == pe: continue
                if tin[w] == -1:
                    if v == s: rk += 1
                    tin[w] = low[w] = timer; timer += 1
                    stack.append((w, eid, 0))
                else:
                    low[v] = min(low[v], tin[w])
            else:
                stack.pop()
                if stack:
                    u = stack[-1][0]
                    low[u] = min(low[u], low[v])
                    if u != s and low[v] >= tin[u]: cut.add(u)
        if rk >= 2: cut.add(s)
    return cut


def art_no_root_guard(n, edges):
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    tin = [-1]*n; low = [0]*n; timer = 0; cut = set()
    for s in range(n):
        if tin[s] != -1: continue
        tin[s] = low[s] = timer; timer += 1
        stack = [(s, -1, 0)]
        while stack:
            v, pe, i = stack[-1]
            if i < len(adj[v]):
                stack[-1] = (v, pe, i+1)
                w, eid = adj[v][i]
                if eid == pe: continue
                if tin[w] == -1:
                    tin[w] = low[w] = timer; timer += 1
                    stack.append((w, eid, 0))
                else:
                    low[v] = min(low[v], tin[w])
            else:
                stack.pop()
                if stack:
                    u = stack[-1][0]
                    low[u] = min(low[u], low[v])
                    if low[v] >= tin[u]: cut.add(u)      # BUG: no `u != s` guard
    return cut


def art_root_skipped(n, edges):
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    tin = [-1]*n; low = [0]*n; timer = 0; cut = set()
    for s in range(n):
        if tin[s] != -1: continue
        tin[s] = low[s] = timer; timer += 1
        stack = [(s, -1, 0)]
        while stack:
            v, pe, i = stack[-1]
            if i < len(adj[v]):
                stack[-1] = (v, pe, i+1)
                w, eid = adj[v][i]
                if eid == pe: continue
                if tin[w] == -1:
                    tin[w] = low[w] = timer; timer += 1
                    stack.append((w, eid, 0))
                else:
                    low[v] = min(low[v], tin[w])
            else:
                stack.pop()
                if stack:
                    u = stack[-1][0]
                    low[u] = min(low[u], low[v])
                    if u != s and low[v] >= tin[u]: cut.add(u)
        # BUG: the root is never tested at all
    return cut


P = [(0, 1), (1, 2)]                 # the path 0-1-2, DFS starts at vertex 0
print("path 0-1-2 : correct", sorted(art_ok(3, P)), " no-root-guard", sorted(art_no_root_guard(3, P)))
assert art_ok(3, P) == {1}
assert art_no_root_guard(3, P) == {0, 1}      # WRONG: 0 is a leaf of the path

S = [(0, 1), (0, 2)]                 # the star 1-0-2, DFS starts at the centre 0
print("star 1-0-2 : correct", sorted(art_ok(3, S)), " root-skipped", sorted(art_root_skipped(3, S)))
assert art_ok(3, S) == {0}
assert art_root_skipped(3, S) == set()        # WRONG: 0 is exactly the cut vertex
print("both root mistakes verified, in both directions")
```

The path `0-1-2` with the DFS starting at `0`: the correct answer is `{1}`. Without the
`u != s` guard the root passes the test vacuously (`low[child] >= tin[root] = 0` is always
true) and you get `{0, 1}`. The star `1-0-2` with DFS from the centre: correct answer `{0}`;
skipping the root entirely gives `{}`. **Both directions of the mistake produce wrong answers
on three-vertex graphs**, which is why this is worth a hard-coded test in your own template.

**M3 — thinking "cut vertex exists" answers LC 1568.** Input `[[1,1]]`: no cut vertex, correct
answer 2. Verified in the code block above.

**M4 — a wrong brute-force oracle.** Using `comps(v) > base - 1` flags every degree-≤1 vertex,
because deleting a vertex removes it from the count. Verified: with that oracle, the graph
`n=6, edges=[(3,5)]` "proves" that 3 and 5 are cut vertices. They are not.

## 7. Interview variations

- **Block-cut tree.** Build a bipartite tree: one node per block, one node per cut vertex, an
  edge when the cut vertex lies in the block. Any two vertices' "must-pass" vertices are the cut
  vertices on the path between their blocks. This is the vertex analogue of the bridge tree.
- **"Is the graph 2-vertex-connected?"** — connected, `V >= 3`, and no articulation points.
- **"How many components if I delete each vertex?"** — the corollary in §5, computed for all
  vertices in one DFS.
- **"Minimum vertices to delete to disconnect s from t"** — not this pattern: vertex min cut,
  Pattern 9 with vertex splitting.
- **Directed graphs** — "removal disconnects" is not well defined; ask whether they mean
  "increases the number of SCCs" (Pattern 3) or "s can no longer reach t" (Pattern 9).

Biconnected components, since they are the same DFS plus an edge stack:

```python
def biconnected_components(n, edges):
    """Partition the EDGES into blocks. One low-link DFS plus a stack of edge ids."""
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    tin = [-1]*n; low = [0]*n; timer = 0
    estack = []; blocks = []
    for s in range(n):
        if tin[s] != -1:
            continue
        tin[s] = low[s] = timer; timer += 1
        stack = [(s, -1, 0)]
        while stack:
            v, pe, i = stack[-1]
            if i < len(adj[v]):
                stack[-1] = (v, pe, i + 1)
                w, eid = adj[v][i]
                if eid == pe:
                    continue
                if tin[w] == -1:
                    estack.append(eid)                 # tree edge: push on descent
                    tin[w] = low[w] = timer; timer += 1
                    stack.append((w, eid, 0))
                elif tin[w] < tin[v]:                  # back edge, seen going UP: push once
                    estack.append(eid)
                    low[v] = min(low[v], tin[w])
            else:
                stack.pop()
                if stack:
                    u = stack[-1][0]
                    low[u] = min(low[u], low[v])
                    if low[v] >= tin[u]:               # u is a cut vertex (or the root): close
                        blk = []
                        while True:
                            e = estack.pop(); blk.append(e)
                            if e == pe:
                                break
                        blocks.append(blk)
    return blocks


from itertools import combinations

def all_simple_cycles(n, edges):
    """Every edge subset forming a single simple cycle: all degrees 2, and connected."""
    out = []
    m = len(edges)
    for r in range(3, m + 1):
        for sub in combinations(range(m), r):
            deg = [0]*n
            for i in sub:
                u, v = edges[i]; deg[u] += 1; deg[v] += 1
            if any(d not in (0, 2) for d in deg):
                continue
            verts = [v for v in range(n) if deg[v]]
            a = {v: [] for v in verts}
            for i in sub:
                u, v = edges[i]; a[u].append(v); a[v].append(u)
            seen = {verts[0]}; st = [verts[0]]
            while st:
                x = st.pop()
                for y in a[x]:
                    if y not in seen: seen.add(y); st.append(y)
            if len(seen) == len(verts):
                out.append(set(sub))
    return out


def bcc_brute(n, edges):
    """Definition: e ~ f iff e == f or some simple cycle contains both."""
    m = len(edges)
    par = list(range(m))
    def find(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for cyc in all_simple_cycles(n, edges):
        c = list(cyc)
        for i in c[1:]:
            a, b = find(c[0]), find(i)
            if a != b: par[a] = b
    d = {}
    for i in range(m):
        d.setdefault(find(i), set()).add(i)
    return {frozenset(s) for s in d.values()}


import random
random.seed(91)
for _ in range(1200):
    n = random.randint(1, 6)
    pool = [(u, v) for u in range(n) for v in range(u+1, n)]
    random.shuffle(pool)
    edges = pool[:random.randint(0, len(pool))]
    got = {frozenset(b) for b in biconnected_components(n, edges)}
    assert got == bcc_brute(n, edges), (n, edges)
print("biconnected components == 'edges sharing a simple cycle' equivalence classes, 1200 graphs")
```

The `elif tin[w] < tin[v]` guard is the one subtle line: a back edge is seen twice (once from
each endpoint) and must be pushed only when it points *upward*, or it lands in two blocks.

## 8. Practice problems — NO solutions

**Entry ticket**
- 200. Number of Islands
- 1971. Find if Path Exists in Graph

**Core**
- 1568. Minimum Number of Days to Disconnect Island
- 928. Minimize Malware Spread II
- 1245. Tree Diameter (different technique, same DFS discipline)

**Stretch**
- SPOJ SUBMERGE — number of components after removing each articulation point
- Codeforces 962F. Simple Cycles Edges (blocks that are exactly one cycle)
- UVa 315 Network, UVa 796 Critical Links (the classic pair: cut vertices, then bridges)
---

# Pattern 3 — Strongly connected components

## 1. Intuition, no code

In a **directed** graph, `u ~ v` iff `u` reaches `v` **and** `v` reaches `u`. That is an
equivalence relation (reflexive, symmetric by construction, transitive by concatenating paths),
so it partitions the vertices. The classes are the **strongly connected components**.

Two ways to find them, and they are genuinely different ideas — worth knowing both, because
each one is the easier one for some problem.

**Tarjan, one pass.** Run one DFS. Maintain a stack of every vertex discovered but not yet
assigned a component. Compute `low[v]` as before, but with one restriction: an edge `v → w`
with `w` already visited contributes `tin[w]` **only if `w` is still on that stack**. Then
`low[v] == tin[v]` says "nothing in my subtree can escape to anything discovered before me and
still unassigned" — which is exactly "I am the earliest-discovered vertex of my SCC". Pop the
stack down to `v`; that is one component.

The on-stack test is the entire difference between undirected and directed low-link. In an
undirected graph every non-tree edge goes to an ancestor, so "already visited" implied "still
on the stack". In a directed graph, **cross edges exist** (§0.3), and a cross edge points into a
component that is already *finished*. Following it would merge two genuinely different SCCs.

**Kosaraju, two passes.** DFS the graph, recording vertices by **decreasing finish time**. Then
DFS the **reverse** graph in that order; each tree you grow is exactly one SCC. Why that works
is not obvious and is proved in §5 — it is one of the few proofs in graph theory worth being
able to reproduce, because the same "finish times respect the condensation" lemma is what makes
topological sort by DFS work.

Which to use? Tarjan is one pass and gives components in **reverse topological order** of the
condensation for free. Kosaraju is two passes plus the reverse graph, and gives **forward**
topological order for free. Tarjan is faster in practice; Kosaraju is easier to write correctly
from scratch under pressure, because there is no `low` and no on-stack flag to get wrong.

## 2. Recognition — how to spot it

Legal when the graph is **directed** and the question involves **mutual** reachability:

- "every node can reach every other node" / "strongly connected";
- "the minimum number of edges to add so everyone can reach everyone" (Pattern 4);
- anything where **cycles must be collapsed** before a DP can run — "maximum score on a walk",
  "longest chain of dependencies but there are cycles";
- 2-SAT ("at most one of these two", "if A then B") — §7;
- "a group of people who all mutually follow each other";
- "eventual safe states" (LC 802): the safe nodes are exactly those that reach no cycle.

**Looks applicable but is not:**

- *"Does this directed graph have a cycle?"* — one DFS with three colours, or Kahn's algorithm.
  You do not need components, only a yes/no. Reaching for Tarjan is 30 extra lines for the same
  answer.
- *"Course schedule"* (LC 207/210) — topological sort. SCC would work (a cycle is an SCC of size
  ≥ 2) but it is strictly more machinery.
- *"Number of connected components in an **undirected** graph"* — union-find. Strong
  connectivity is not a concept there.
- *"Find all nodes reachable from s"* — one BFS.

## 3. Minimal template, derived from the invariant

**Tarjan.** Start from the undirected template and change exactly three things.

1. `adj` is directed; there is no "entering edge" to skip, because a directed edge `v → w` and
   an edge `w → v` are different edges. Drop the `pe` machinery entirely.
2. Maintain `stk` (vertices discovered, not yet assigned) and `on[v]` (a boolean, so the test is
   O(1) rather than a linear scan).
3. The non-tree fold becomes `elif on[w]: low[v] = min(low[v], tin[w])`. **Only on-stack.** A
   `w` that is visited and off-stack sits in a finished SCC; its `tin` says nothing about
   whether `v` can be reached *from* it.
4. The output test: on popping `v`, if `low[v] == tin[v]`, pop `stk` down to and including `v`
   and label that whole run with a fresh component id.

Why does `low[v] == tin[v]` mean "root of an SCC"? `low[v] < tin[v]` means some vertex in `v`'s
subtree reaches a still-unassigned vertex discovered *before* `v`. That vertex reaches `v`
(it is an ancestor), and `v` reaches it, so they share an SCC and `v` is not its earliest
vertex. Conversely if `low[v] == tin[v]`, nothing below escapes above, so `v`'s SCC is exactly
what is left on the stack above `v`.

```python
def tarjan_scc(n, adj):
    """comp[v] = SCC id. Ids are emitted in REVERSE topological order of the condensation."""
    tin = [-1] * n
    low = [0] * n
    comp = [-1] * n
    on = [False] * n                                  # change 2: O(1) "still unassigned?" test
    stk = []
    timer = 0
    ncomp = 0
    for s in range(n):
        if tin[s] != -1:
            continue
        work = [(s, 0)]                               # change 1: no entering-edge field
        tin[s] = low[s] = timer; timer += 1
        stk.append(s); on[s] = True
        while work:
            v, i = work[-1]
            if i < len(adj[v]):
                work[-1] = (v, i + 1)
                w = adj[v][i]
                if tin[w] == -1:
                    tin[w] = low[w] = timer; timer += 1
                    stk.append(w); on[w] = True
                    work.append((w, 0))
                elif on[w]:                           # change 3: ONLY if still on the stack
                    low[v] = min(low[v], tin[w])
            else:
                work.pop()
                if low[v] == tin[v]:                  # change 4: v is the root of an SCC
                    while True:
                        w = stk.pop(); on[w] = False
                        comp[w] = ncomp
                        if w == v:
                            break
                    ncomp += 1
                if work:
                    u = work[-1][0]
                    low[u] = min(low[u], low[v])
    return ncomp, comp


def kosaraju_scc(n, adj):
    """comp[v] = SCC id. Ids are emitted in FORWARD topological order of the condensation."""
    radj = [[] for _ in range(n)]
    for u in range(n):
        for v in adj[u]:
            radj[v].append(u)
    seen = [False] * n
    order = []                                        # vertices by INCREASING finish time
    for s in range(n):
        if seen[s]:
            continue
        seen[s] = True
        st = [(s, 0)]
        while st:
            v, i = st[-1]
            if i < len(adj[v]):
                st[-1] = (v, i + 1)
                w = adj[v][i]
                if not seen[w]:
                    seen[w] = True
                    st.append((w, 0))
            else:
                st.pop()
                order.append(v)                       # v finishes here
    comp = [-1] * n
    ncomp = 0
    for v in reversed(order):                         # DECREASING finish time
        if comp[v] != -1:
            continue
        st = [v]; comp[v] = ncomp
        while st:
            x = st.pop()
            for y in radj[x]:                         # walk the REVERSE graph
                if comp[y] == -1:
                    comp[y] = ncomp; st.append(y)
        ncomp += 1
    return ncomp, comp


def scc_brute(n, adj):
    """The definition: u ~ v iff u reaches v and v reaches u. Transitive closure."""
    R = [[False]*n for _ in range(n)]
    for u in range(n):
        R[u][u] = True
        for v in adj[u]:
            R[u][v] = True
    for k in range(n):                                # Floyd-Warshall on booleans
        for i in range(n):
            if R[i][k]:
                Rk, Ri = R[k], R[i]
                for j in range(n):
                    if Rk[j]:
                        Ri[j] = True
    groups, seen = [], [False]*n
    for u in range(n):
        if seen[u]:
            continue
        g = frozenset(v for v in range(n) if R[u][v] and R[v][u])
        for v in g:
            seen[v] = True
        groups.append(g)
    return set(groups)


def partition_of(n, comp):
    d = {}
    for v in range(n):
        d.setdefault(comp[v], set()).add(v)
    return {frozenset(s) for s in d.values()}


def condensation(n, adj, comp, ncomp):
    cadj = [set() for _ in range(ncomp)]
    for u in range(n):
        for v in adj[u]:
            if comp[u] != comp[v]:
                cadj[comp[u]].add(comp[v])
    return [sorted(s) for s in cadj]


import random
random.seed(11)
for _ in range(2000):
    n = random.randint(1, 9)
    adj = [[v for v in range(n) if v != u and random.random() < 0.3] for u in range(n)]
    want = scc_brute(n, adj)
    nt, ct = tarjan_scc(n, adj)
    nk, ck = kosaraju_scc(n, adj)
    assert partition_of(n, ct) == want, ("tarjan", n, adj)
    assert partition_of(n, ck) == want, ("kosaraju", n, adj)
    assert nt == nk == len(want)
    for a, outs in enumerate(condensation(n, adj, ct, nt)):
        for b in outs:
            assert b < a, ("tarjan ids are not reverse-topological", n, adj)
    for a, outs in enumerate(condensation(n, adj, ck, nk)):
        for b in outs:
            assert b > a, ("kosaraju ids are not topological", n, adj)
print("Tarjan and Kosaraju both match the reachability-matrix definition on 2000 digraphs;")
print("Tarjan's ids are reverse-topological, Kosaraju's are topological")
```

## 4. Worked example — Codeforces-style *minimum edges to make the graph strongly connected*

**a. Problem.** A directed graph with `n` vertices and `m` edges. Add the minimum number of
directed edges so that every vertex reaches every other vertex. Return that minimum.
(Codeforces 22E "Scheme", CF 999E "Reaching Points"/"Reachability from the Capital" and
AtCoder-style variants are all this question with decoration; the LeetCode-shaped version is
"minimum edges so that all nodes are mutually reachable".) Constraints in the CP versions:
`n, m <= 10^5`, so anything super-linear in `n·m` is out.

**Thought process — what actually goes through your head, in order:**

1. *"Every vertex reaches every other" = the whole graph is one SCC.* So the question is "how
   far is this graph from being one SCC". The first useful move is to notice what is already
   settled: inside an existing SCC nothing needs to change, because those vertices already
   reach each other. So the *only* structure that matters is the graph **between** SCCs.
2. *First idea: count SCCs and answer `k - 1`, like joining `k` components with `k-1` edges in
   the undirected case.* Concretely wrong. Take the 2-vertex graph `0 → 1`: two SCCs, and
   `k - 1 = 1` is right here (add `1 → 0`). Now take `0 → 1`, `0 → 2`: three SCCs, `k - 1 = 2`,
   and indeed 2 works (`1 → 0`, `2 → 0`… wait, that leaves 1 and 2 mutually unreachable — no:
   `1 → 0 → 2` and `2 → 0 → 1`, so it does work). But take three isolated vertices with no
   edges: `k = 3` and the answer is 3 (a directed cycle), not 2. **Killed by a concrete
   input.** The undirected intuition fails because a directed edge only helps in one direction.
3. *Second idea: think about what an added edge can accomplish.* Condense first — the
   condensation is a DAG (proved in Pattern 4 §5). In a DAG, a vertex with in-degree 0 (a
   **source**) can never be reached; a vertex with out-degree 0 (a **sink**) can never reach
   anything. Every source needs at least one new incoming edge and every sink needs at least
   one new outgoing edge. One added edge has one head and one tail, so it can fix at most one
   source and at most one sink. Hence **answer ≥ max(#sources, #sinks)**.
4. *Is that bound achievable?* Here I nearly went wrong again: I wanted to say "pair each sink
   to a source and you are done", but with 3 sinks and 1 source that gives 3 edges while
   `max = 3` — fine — and with 1 sink and 3 sources it gives 3 too. The real construction
   (§5) chains sinks to sources cyclically and then attaches the leftovers, and it costs
   exactly `max(#sources, #sinks)`. The one case the formula gets wrong is a graph that is
   **already one SCC**: then there are no sources and no sinks in a one-node DAG… actually a
   single-node DAG has in-degree 0 *and* out-degree 0, so the formula returns 1 instead of 0.
   **Special-case `ncomp == 1` → 0.** That is the trap, and it is why I test the formula
   against brute force before trusting it.
5. *The cue that fired the whole thing:* **"directed + mutual reachability + add edges" →
   condense to a DAG and reason about sources and sinks.** Once the graph is a DAG the question
   has only two moving parts.

**b. Brute force.** Enumerate subsets of the non-edges in increasing size; for each, add them
and test strong connectivity with two BFS (forward from 0, backward from 0). **Time
O(2^(n²) · (V+E))** — astronomically bad, but it is an exact oracle for `n <= 5` and that is
what it is for.

**c. The key observation.** Only the **condensation** matters, it is a DAG, and in a DAG the
obstruction to strong connectivity is exactly: sources cannot be entered, sinks cannot be left.
The lower bound `max(#sources, #sinks)` is forced, and it is attainable.

**d. Derivation.** Condense (Tarjan, Θ(V+E)). If there is one component, the answer is 0.
Otherwise count components with condensation in-degree 0 and with out-degree 0, and return the
larger. Θ(V+E) overall.

**e. Dry run.** Graph on 6 vertices: `0→1, 1→0` (SCC A), `2→3, 3→2` (SCC B), `4` alone (C),
`5` alone (D); plus `0→2`, `2→4`, `0→5`.

| step | state |
|---|---|
| SCCs | A = {0,1}, B = {2,3}, C = {4}, D = {5} |
| condensation edges | A→B, B→C, A→D |
| in-degrees | A: 0, B: 1, C: 1, D: 1 |
| out-degrees | A: 2, B: 1, C: 0, D: 0 |
| sources | {A} → 1 |
| sinks | {C, D} → 2 |
| answer | max(1, 2) = **2** |

Sanity check by hand: add `C→A` and `D→A`. Now `A→B→C→A` and `A→D→A`, so every component
reaches every other. Two edges, and one is impossible because two different sinks each need
their own outgoing edge.

**f. Code.**

```python
def tarjan_scc(n, adj):
    tin = [-1]*n; low = [0]*n; comp = [-1]*n; on = [False]*n
    stk = []; timer = 0; ncomp = 0
    for s in range(n):
        if tin[s] != -1: continue
        work = [(s, 0)]
        tin[s] = low[s] = timer; timer += 1
        stk.append(s); on[s] = True
        while work:
            v, i = work[-1]
            if i < len(adj[v]):
                work[-1] = (v, i + 1)
                w = adj[v][i]
                if tin[w] == -1:
                    tin[w] = low[w] = timer; timer += 1
                    stk.append(w); on[w] = True; work.append((w, 0))
                elif on[w]:
                    low[v] = min(low[v], tin[w])
            else:
                work.pop()
                if low[v] == tin[v]:
                    while True:
                        w = stk.pop(); on[w] = False; comp[w] = ncomp
                        if w == v: break
                    ncomp += 1
                if work:
                    u = work[-1][0]
                    low[u] = min(low[u], low[v])
    return ncomp, comp


def min_edges_to_strongly_connect(n, adj):
    ncomp, comp = tarjan_scc(n, adj)
    if ncomp == 1:
        return 0                                     # the trap: the formula would say 1
    indeg = [0]*ncomp; outdeg = [0]*ncomp
    seen = set()
    for u in range(n):
        for v in adj[u]:
            a, b = comp[u], comp[v]
            if a != b and (a, b) not in seen:        # de-duplicate parallel condensation edges
                seen.add((a, b)); outdeg[a] += 1; indeg[b] += 1
    sources = sum(1 for c in range(ncomp) if indeg[c] == 0)
    sinks   = sum(1 for c in range(ncomp) if outdeg[c] == 0)
    return max(sources, sinks)


from itertools import combinations

def is_strongly_connected(n, adj):
    def reach(g, s):
        seen = {s}; st = [s]
        while st:
            x = st.pop()
            for y in g[x]:
                if y not in seen:
                    seen.add(y); st.append(y)
        return seen
    radj = [[] for _ in range(n)]
    for u in range(n):
        for v in adj[u]:
            radj[v].append(u)
    return len(reach(adj, 0)) == n and len(reach(radj, 0)) == n


def brute_min_edges(n, adj):
    if n == 1:
        return 0
    have = {(u, v) for u in range(n) for v in adj[u]}
    missing = [(u, v) for u in range(n) for v in range(n) if u != v and (u, v) not in have]
    for k in range(len(missing) + 1):
        for add in combinations(missing, k):
            g = [list(adj[u]) for u in range(n)]
            for u, v in add:
                g[u].append(v)
            if is_strongly_connected(n, g):
                return k
    return None


# the dry-run graph
adj = [[1, 2, 5], [0], [3, 4], [2], [], []]
assert min_edges_to_strongly_connect(6, adj) == 2

assert min_edges_to_strongly_connect(2, [[1], []]) == 1          # 0 -> 1
assert min_edges_to_strongly_connect(3, [[], [], []]) == 3       # three isolated vertices
assert min_edges_to_strongly_connect(3, [[1], [2], [0]]) == 0    # already one SCC

import random
random.seed(3)
for _ in range(300):
    n = random.randint(1, 5)
    adj = [[v for v in range(n) if v != u and random.random() < 0.35] for u in range(n)]
    a, b = min_edges_to_strongly_connect(n, adj), brute_min_edges(n, adj)
    assert a == b, (n, adj, a, b)
print("max(#sources, #sinks) == exhaustive minimum edge addition, 300 random digraphs (n<=5)")
```

**g. Complexity.** **Time Θ(V+E)** — one Tarjan pass (each vertex pushed once, each edge
scanned once) plus one pass over the edges to build degrees. **Space Θ(V+E)** — the adjacency,
the DFS stack, the SCC stack, and four O(V) arrays.

## 5. Correctness / invariant proof

### 5a. Tarjan

**Invariant.** At any moment, `stk` holds exactly the vertices that have been discovered and
not yet assigned to a component, in discovery order; and for every such vertex `x`, `x` can
reach the current DFS vertex.

*(The second half is why the stack is a legitimate "candidate pool": if `v` later reaches back
to some `x` on the stack, then `x ⇝ v` and `v ⇝ x`, so they are in one SCC.)*

**Claim.** On popping `v`, `low[v] == tin[v]` **iff** `v` is the earliest-discovered vertex of
its SCC, and in that case the vertices above `v` on `stk` are exactly the rest of that SCC.

*Proof.* (⇒) Suppose `low[v] == tin[v]` but `v` is not the earliest of its SCC; let `r` be that
earliest vertex, so `tin[r] < tin[v]` and `v ⇝ r`. Since `r` was discovered first and `r ⇝ v`,
`v` is a descendant of `r` in the DFS tree (white-path theorem: at time `tin[r]`, the whole path
`r ⇝ v` is white). `r` has not been assigned a component yet — its whole SCC including `v` is
still open — so `r` is on `stk`. The path `v ⇝ r` leaves `v`'s subtree at some edge `(x, y)`
with `x` in the subtree and `y` on `stk` with `tin[y] <= tin[r] < tin[v]`. That edge's fold gives
`low[v] <= tin[y] < tin[v]`. Contradiction.

(⇐) Suppose `v` is earliest in its SCC but `low[v] < tin[v]`. Then some `x` in `v`'s subtree has
an edge to some on-stack `y` with `tin[y] < tin[v]`. By the invariant `y ⇝` (current DFS vertex)
`⇝ v` — more carefully, `y` is on the stack so it is an ancestor of the current vertex or on a
still-open path to it, and `y ⇝ v` holds. Also `v ⇝ x → y`. So `y` and `v` are in one SCC with
`tin[y] < tin[v]`, contradicting minimality. ∎

**Why the on-stack test is not optional.** Without it, an edge into a *finished* SCC lowers
`low[v]` to a `tin` outside `v`'s component; then `low[v] != tin[v]` forever and `v` is never
recognised as a root, so it is never popped and never assigned:

```python
def tarjan_scc(n, adj):
    tin = [-1]*n; low = [0]*n; comp = [-1]*n; on = [False]*n
    stk = []; timer = 0; ncomp = 0
    for s in range(n):
        if tin[s] != -1: continue
        work = [(s, 0)]; tin[s] = low[s] = timer; timer += 1
        stk.append(s); on[s] = True
        while work:
            v, i = work[-1]
            if i < len(adj[v]):
                work[-1] = (v, i+1); w = adj[v][i]
                if tin[w] == -1:
                    tin[w] = low[w] = timer; timer += 1
                    stk.append(w); on[w] = True; work.append((w, 0))
                elif on[w]:
                    low[v] = min(low[v], tin[w])
            else:
                work.pop()
                if low[v] == tin[v]:
                    while True:
                        w = stk.pop(); on[w] = False; comp[w] = ncomp
                        if w == v: break
                    ncomp += 1
                if work:
                    u = work[-1][0]; low[u] = min(low[u], low[v])
    return ncomp, comp


def tarjan_no_onstack(n, adj):
    tin = [-1]*n; low = [0]*n; comp = [-1]*n
    stk = []; timer = 0; ncomp = 0
    for s in range(n):
        if tin[s] != -1: continue
        work = [(s, 0)]; tin[s] = low[s] = timer; timer += 1
        stk.append(s)
        while work:
            v, i = work[-1]
            if i < len(adj[v]):
                work[-1] = (v, i+1); w = adj[v][i]
                if tin[w] == -1:
                    tin[w] = low[w] = timer; timer += 1
                    stk.append(w); work.append((w, 0))
                else:
                    low[v] = min(low[v], tin[w])        # BUG: no on-stack check
            else:
                work.pop()
                if low[v] == tin[v]:
                    while True:
                        w = stk.pop(); comp[w] = ncomp
                        if w == v: break
                    ncomp += 1
                if work:
                    u = work[-1][0]; low[u] = min(low[u], low[v])
    return ncomp, comp


A = [[1], [0], [0]]                    # 0 <-> 1 (one SCC), and a cross edge 2 -> 0
print("graph 0->1, 1->0, 2->0")
print("  correct comp[]:", tarjan_scc(3, A)[1], "-> SCCs {0,1} and {2}")
print("  no on-stack   :", tarjan_no_onstack(3, A)[1], "-> vertex 2 never gets a component")
assert tarjan_scc(3, A)[1] == [0, 0, 1]
assert tarjan_no_onstack(3, A)[1][2] == -1
```

Vertex 2's only edge is the cross edge `2 → 0`. Because `0` is visited, the buggy version folds
`tin[0] = 0` into `low[2]`, so `low[2] = 0 != tin[2] = 2`, the root test never fires, and `2` is
left on the stack with `comp[2] = -1`. **The output is not "slightly wrong"; it is missing a
vertex.**

### 5b. Kosaraju — the proof worth knowing

Write `d(C)` and `f(C)` for the minimum discovery time and the **maximum finish time** over the
vertices of an SCC `C` in the first DFS.

> **Lemma.** If `C ≠ C'` are SCCs and `G` has an edge `u → v` with `u ∈ C`, `v ∈ C'`, then
> `f(C) > f(C')`.

*Proof, two cases.*

- **`d(C) < d(C')`.** Let `x` be the first vertex of `C` discovered. At time `d(x)` every
  vertex of `C` is white (x is first in C) and every vertex of `C'` is white (because
  `d(C') > d(C) = d(x)`). From `x` there is a white path to every vertex of `C` (inside `C`,
  which is strongly connected) and to every vertex of `C'` (go inside `C` to `u`, cross to `v`,
  then inside `C'`). By the **white-path theorem**, all of `C ∪ C'` become descendants of `x`,
  so all of them finish before `x` does. Hence `f(C) = f(x) > f(C')`.
- **`d(C') < d(C)`.** Let `y` be the first vertex of `C'` discovered. At `d(y)`, all of `C'` is
  white, so all of `C'` becomes descendants of `y` and `f(C') = f(y)`. Now: is there a path from
  `C'` to `C`? No — there is already an edge `C → C'`, and a path back would make `C ∪ C'` one
  SCC. So the DFS from `y` never reaches `C`, and every vertex of `C` is still white when `y`
  finishes. Every vertex of `C` therefore finishes after `f(y)`, giving `f(C) > f(C') `. ∎

> **Corollary.** In the reverse graph `Gᵀ`, an edge from `C` to `C'` exists iff `G` has an edge
> from `C'` to `C`, which by the Lemma forces `f(C') > f(C)`.

**Theorem.** Processing vertices in decreasing `f` and DFS-ing `Gᵀ`, each tree is exactly one
SCC.

*Proof by induction on the trees produced.* The first vertex `x` processed has the global
maximum finish time, so its component `C` has the maximum `f`. In `Gᵀ`, every edge out of `C`
goes to some `C''` with `f(C'') > f(C)` (Corollary) — impossible, since `f(C)` is maximum. So
the DFS from `x` in `Gᵀ` cannot leave `C`; and it covers all of `C`, because `C` is strongly
connected in `G` and therefore also in `Gᵀ`. So the first tree is exactly `C`. Now delete `C`
and repeat: among the remaining components, the next unvisited vertex in decreasing `f` order
again belongs to the component with maximum `f` **among those left**, and the Corollary again
forbids escaping into a remaining component. ∎

That is why "decreasing finish time" is the right order and why the *reverse* graph is the one
you search. Reverse the two and it silently fails: a plain second DFS on `G` in decreasing
finish order just re-walks the same reachability and merges whole chains of components.

### 5c. Both orderings are free

- **Tarjan**: an SCC is popped only after every SCC reachable from it has been popped (its
  vertices had to finish first). So if `C → C'` in the condensation, `id(C') < id(C)`:
  **decreasing id is a topological order**, i.e. `for c in range(ncomp)` visits successors
  first. That is exactly what a "collect from my successors" DP wants — no sort needed.
- **Kosaraju**: the first tree is a source of the condensation, and after deleting it the next
  is a source of the rest. So **increasing id is a topological order**.

Both claims are asserted in the randomised test in §3 and hold on all 2000 graphs.

## 6. Common mistakes, with counterexamples

**M1 — dropping the on-stack test.** Verified above: `0→1, 1→0, 2→0` leaves `comp[2] = -1`.

**M2 — using `low[w]` instead of `tin[w]` for an on-stack `w`.** This variant is *also* correct
for producing the components (it is a common textbook form), but the `low` array it produces is
not the "one back edge" quantity, so do not then reuse `low` for anything else. Do not
memorise; if in doubt write `tin`, which matches the definition.

**M3 — running Kosaraju's second pass on the forward graph.**

```python
def kosaraju(n, adj, reverse_second_pass=True):
    radj = [[] for _ in range(n)]
    for u in range(n):
        for v in adj[u]:
            radj[v].append(u)
    seen = [False]*n; order = []
    for s in range(n):
        if seen[s]: continue
        seen[s] = True; st = [(s, 0)]
        while st:
            v, i = st[-1]
            if i < len(adj[v]):
                st[-1] = (v, i+1); w = adj[v][i]
                if not seen[w]:
                    seen[w] = True; st.append((w, 0))
            else:
                st.pop(); order.append(v)
    g2 = radj if reverse_second_pass else adj
    comp = [-1]*n; ncomp = 0
    for v in reversed(order):
        if comp[v] != -1: continue
        st = [v]; comp[v] = ncomp
        while st:
            x = st.pop()
            for y in g2[x]:
                if comp[y] == -1:
                    comp[y] = ncomp; st.append(y)
        ncomp += 1
    return ncomp, comp

A = [[1], [2], []]                                   # the path 0 -> 1 -> 2: three SCCs
print("path 0->1->2   correct:", kosaraju(3, A, True), "  second pass on G:", kosaraju(3, A, False))
assert kosaraju(3, A, True) == (3, [0, 1, 2])
assert kosaraju(3, A, False) == (1, [0, 0, 0])       # WRONG: claims the whole path is one SCC
```

Input `0 → 1 → 2` has three SCCs. Running the second pass on `G` instead of `Gᵀ` returns **one**
component containing all three vertices — the algorithm degenerates into "reachable from the
first vertex".

**M4 — recursion.** Same as everywhere: a 10⁵-vertex chain is a legal SCC input.

**M5 — assuming `comp` ids are a topological order without checking direction.** Tarjan gives
*reverse* topological order, Kosaraju gives forward. Getting this backwards makes a
condensation DP read uninitialised values and produce plausible-but-wrong numbers, with no
crash. Assert it once in your template (as §3 does) and never think about it again.

## 7. Interview variations

- **2-SAT.** A clause `(a ∨ b)` is the pair of implications `¬a → b` and `¬b → a`. Build the
  *implication graph* on `2n` literal-vertices and run SCC: the formula is satisfiable **iff**
  no variable has `x` and `¬x` in the same component. An assignment falls out of the
  topological order: set `x` true iff `comp[x]` comes **later** topologically than `comp[¬x]` —
  with Tarjan's reverse-topological ids that reads `comp[x] < comp[¬x]`.

```python
def tarjan_scc(n, adj):
    tin = [-1]*n; low = [0]*n; comp = [-1]*n; on = [False]*n
    stk = []; timer = 0; ncomp = 0
    for s in range(n):
        if tin[s] != -1: continue
        work = [(s, 0)]; tin[s] = low[s] = timer; timer += 1
        stk.append(s); on[s] = True
        while work:
            v, i = work[-1]
            if i < len(adj[v]):
                work[-1] = (v, i+1); w = adj[v][i]
                if tin[w] == -1:
                    tin[w] = low[w] = timer; timer += 1
                    stk.append(w); on[w] = True; work.append((w, 0))
                elif on[w]:
                    low[v] = min(low[v], tin[w])
            else:
                work.pop()
                if low[v] == tin[v]:
                    while True:
                        w = stk.pop(); on[w] = False; comp[w] = ncomp
                        if w == v: break
                    ncomp += 1
                if work:
                    u = work[-1][0]; low[u] = min(low[u], low[v])
    return ncomp, comp


def two_sat(nvars, clauses):
    """clauses: list of (lit, lit); lit = (var_index, is_positive).
    Vertex 2*i = 'x_i is true', vertex 2*i+1 = 'x_i is false'; negation is XOR 1."""
    node = lambda lit: 2*lit[0] + (0 if lit[1] else 1)
    N = 2*nvars
    adj = [[] for _ in range(N)]
    for a, b in clauses:
        na, nb = node(a), node(b)
        adj[na ^ 1].append(nb)                  # (a or b) == (not a -> b)
        adj[nb ^ 1].append(na)                  #         and (not b -> a)
    _, comp = tarjan_scc(N, adj)
    out = [False]*nvars
    for i in range(nvars):
        if comp[2*i] == comp[2*i+1]:
            return None                         # x and not-x mutually imply -> unsatisfiable
        out[i] = comp[2*i] < comp[2*i+1]        # Tarjan ids are reverse-topological
    return out


from itertools import product
def brute_2sat(nvars, clauses):
    for bits in product([False, True], repeat=nvars):
        if all((bits[v1] == p1) or (bits[v2] == p2) for (v1, p1), (v2, p2) in clauses):
            return list(bits)
    return None

import random
random.seed(101)
sat = unsat = 0
for _ in range(4000):
    nv = random.randint(1, 6)
    clauses = [((random.randrange(nv), random.random() < .5),
                (random.randrange(nv), random.random() < .5))
               for _ in range(random.randint(1, 12))]
    got, want = two_sat(nv, clauses), brute_2sat(nv, clauses)
    assert (got is None) == (want is None), (nv, clauses)
    if got is None:
        unsat += 1
    else:
        sat += 1
        assert all((got[v1] == p1) or (got[v2] == p2) for (v1, p1), (v2, p2) in clauses)
print(f"2-SAT via SCC agrees with exhaustive search on 4000 formulas ({sat} sat, {unsat} unsat)")
```

- **LC 802 Eventual Safe States.** A node is safe iff every path from it ends at a terminal.
  Equivalent: it cannot reach any cycle. Reverse the graph and run Kahn from the terminals, or
  condense and mark every SCC of size ≥ 2 (plus self-loops) as unsafe. Two lines either way.
- **"Semi-connected"** (for every pair, one reaches the other): condense; the graph is
  semi-connected iff the condensation has a **Hamiltonian path**, which in a DAG means the
  topological order is unique — check that consecutive topological vertices are joined.
- **Counting SCC-collapsed cycles / "how many nodes are on some cycle"**: sum the sizes of all
  SCCs of size ≥ 2, plus vertices with self-loops.

## 8. Practice problems — NO solutions

**Entry ticket**
- 207. Course Schedule
- 210. Course Schedule II
- 802. Find Eventual Safe States

**Core**
- 1192. Critical Connections in a Network (the undirected sibling)
- 1568. Minimum Number of Days to Disconnect Island
- 2101. Detonate the Maximum Bombs (reachability, and SCC makes it clean)

**Stretch**
- Codeforces 427C. Checkposts (SCC + minimum cost / count of ways)
- Codeforces 999E. Reachability from the Capital (the "add fewest edges" family)
- Codeforces 22E. Scheme (the functional-graph version of the same question)
- Codeforces 228E / 776D. 2-SAT with an implication graph
- SPOJ CAPCITY, TOUR (condensation questions)

---

# Pattern 4 — The condensation DAG (SCC's real payoff)

## 1. Intuition, no code

Finding SCCs is rarely the answer. It is a **preprocessing step**, and this is the pattern that
uses it.

Collapse every SCC to a single super-vertex. Keep an edge `C → C'` whenever the original graph
had an edge from some vertex of `C` to some vertex of `C'` (`C ≠ C'`). The result — the
**condensation** — is always a **DAG**. It cannot have a cycle, because a cycle among distinct
SCCs would make all of them mutually reachable, i.e. one SCC.

That is the whole payoff, and it is worth saying in one sentence:

> **SCC turns any directed graph into a DAG, and a DAG is where dynamic programming works.**

Directed problems that ask for a maximum or a count over walks are ill-posed on a cyclic graph
(a cycle can be walked forever) or at least not expressible as a DP (the recurrence would be
circular). Condensing removes exactly that obstruction. And the payoff has a bonus: *inside*
an SCC you can reach everything from everything, so a walk entering an SCC can collect the
**whole** component before leaving. Component-level aggregates (sum of node values, count of
vertices, max weight) are computed once and used atomically.

## 2. Recognition — how to spot it

You need SCC + condensation when **all three** hold:

1. the graph is **directed**;
2. it **may contain cycles** (nothing in the statement forbids them);
3. the question is an optimisation or a count over **paths/walks**, or about the global shape
   of reachability ("can everyone reach everyone", "which nodes are reachable from all").

The tell is usually a *sentence you would otherwise ignore*: "you may visit a node more than
once", "the roads are one-way", "there may be cycles". Whenever a DP over a directed graph
would be circular, condensation is the fix.

**Looks applicable but is not:**

- *"Longest increasing path in a matrix"* (LC 329). The graph (cell → strictly larger
  neighbour) is **already acyclic** because the values strictly increase, so there are no SCCs
  of size > 1 and condensation is a no-op. Memoised DFS is the answer.
- *"Course schedule"* — if a cycle exists the answer is "impossible", not "collapse it". Read
  what the problem wants done with the cycle before condensing.
- *"Number of paths from s to t"* in a graph with a cycle on an s–t path: the answer is
  infinite, and condensing does not fix that — it changes the question. Detect and report.

## 3. Minimal template, derived from the invariant

The invariant is: **`comp[u] != comp[v]` for an edge `u → v` implies `comp` decreases (Tarjan)
or increases (Kosaraju) along that edge**. So:

1. Run Tarjan → `ncomp`, `comp[]`.
2. Aggregate per component: `w[comp[v]] += value[v]` (or `max`, or `+1` for size).
3. Build the condensation adjacency, de-duplicating with a `set` per component (a DAG DP that
   sees a duplicate edge is still correct for `max`, but a *counting* DP is not, so
   de-duplicate by habit).
4. DP in topological order. With Tarjan, `for c in range(ncomp)` **is** reverse-topological, so
   iterating `c = 0 … ncomp-1` visits all successors of `c` before `c` — perfect for
   "best[c] = w[c] + max(best[successor])". No sort, no queue.

```python
def tarjan_scc(n, adj):
    tin = [-1]*n; low = [0]*n; comp = [-1]*n; on = [False]*n
    stk = []; timer = 0; ncomp = 0
    for s in range(n):
        if tin[s] != -1: continue
        work = [(s, 0)]; tin[s] = low[s] = timer; timer += 1
        stk.append(s); on[s] = True
        while work:
            v, i = work[-1]
            if i < len(adj[v]):
                work[-1] = (v, i+1); w = adj[v][i]
                if tin[w] == -1:
                    tin[w] = low[w] = timer; timer += 1
                    stk.append(w); on[w] = True; work.append((w, 0))
                elif on[w]:
                    low[v] = min(low[v], tin[w])
            else:
                work.pop()
                if low[v] == tin[v]:
                    while True:
                        w = stk.pop(); on[w] = False; comp[w] = ncomp
                        if w == v: break
                    ncomp += 1
                if work:
                    u = work[-1][0]; low[u] = min(low[u], low[v])
    return ncomp, comp


def max_value_walk(n, adj, value):
    """Maximum total node value collectible on one walk (nodes counted once).
    A walk may revisit, so an entered SCC yields its WHOLE value."""
    ncomp, comp = tarjan_scc(n, adj)
    w = [0]*ncomp
    for v in range(n):                                   # step 2: aggregate per component
        w[comp[v]] += value[v]
    cadj = [set() for _ in range(ncomp)]                 # step 3: build + de-duplicate
    for u in range(n):
        for v in adj[u]:
            if comp[u] != comp[v]:
                cadj[comp[u]].add(comp[v])
    best = [0]*ncomp                                     # step 4: Tarjan ids are reverse-topo
    for c in range(ncomp):
        best[c] = w[c] + max((best[d] for d in cadj[c]), default=0)
    return max(best)


def brute_max_value_walk(n, adj, value):
    """Exhaustive over (node, visited-mask) states."""
    best = 0
    for s in range(n):
        seen = set(); st = [(s, 1 << s)]
        while st:
            v, mask = st.pop()
            if (v, mask) in seen: continue
            seen.add((v, mask))
            best = max(best, sum(value[i] for i in range(n) if mask >> i & 1))
            for w2 in adj[v]:
                st.append((w2, mask | (1 << w2)))
    return best


import random
random.seed(5)
for _ in range(300):
    n = random.randint(1, 7)
    adj = [[v for v in range(n) if v != u and random.random() < 0.3] for u in range(n)]
    value = [random.randint(0, 9) for _ in range(n)]
    assert max_value_walk(n, adj, value) == brute_max_value_walk(n, adj, value), (n, adj, value)
print("condensation topological DP == exhaustive walk search, 300 random digraphs")

adj = [[1], [2], [0, 3], [4], [5], [3, 6], []]
value = [1, 1, 1, 5, 5, 5, 100]
print("cycle {0,1,2} value 3, cycle {3,4,5} value 15, sink 6 value 100 ->",
      max_value_walk(7, adj, value))
assert max_value_walk(7, adj, value) == 118
```

## 4. Worked example — *maximum score on a walk in a cyclic directed graph*

**a. Problem.** `n` cities, one-way roads `edges[i] = [a, b]`, and `value[i]` gold in city `i`.
You start in any city, drive along roads, and may pass through a city more than once but you
collect its gold only the first time. Return the maximum gold collectible. Constraints:
`1 <= n <= 10^5`, `0 <= edges.length <= 2·10^5`, cycles are allowed.
(This is the shape of the Codeforces "Checkposts" family of problems, and of LeetCode-style
"maximum path score with cycles allowed".)

**Thought process — what actually goes through your head, in order:**

1. *"Maximum over paths" screams DP over the graph.* So I write `best[v] = value[v] +
   max(best[w] for w in adj[v])` and immediately stop, because I have not checked whether the
   graph is acyclic. It says roads are one-way and says nothing about cycles. If there is a
   cycle, that recurrence is circular: `best[0]` depends on `best[1]` depends on `best[0]`.
   Memoisation would either infinite-loop or (with a visited guard) return a value that depends
   on the DFS order — silently wrong, which is worse.
2. *First idea: just do a DFS from every start and track the visited mask.* That is what the
   brute force does and it is `O(n · 2ⁿ)`. Fine for `n = 7`; hopeless for `10^5`. **Killed by
   the constraints.**
3. *Second idea: detect the cycles and… skip them?* Tempting and wrong. A cycle is not an
   obstacle to be avoided — it is a **bonus**. If I can enter a cycle I can drive around it and
   collect *every* city on it, then leave. So cycles should be *rewarded*, not pruned. That
   reframing is the moment the problem changes shape.
4. *And "collect every city on it" generalises:* not just a cycle, but any set of mutually
   reachable cities. Enter one, drive to all of them, leave from any. That set is an SCC. So
   each SCC behaves like **one super-city with the summed gold**. The cue: **"may visit more
   than once" + "one-way roads" → the unit of the problem is the SCC, not the vertex.**
5. *Now check that the reduced problem is well posed.* The condensation is a DAG, the recurrence
   `best[C] = w[C] + max(best[D] for D in succ(C))` has no cycles, and Tarjan hands me the
   components already in reverse topological order, so it is a single `for` loop with no sort.
   The only thing left to be careful about is `default=0` for sinks — a component with no
   successors contributes only its own value.

**b. Brute force.** DFS over states `(city, visited-bitmask)` from every start.
**Time O(n · 2ⁿ · deg)** — one state per (vertex, subset) pair; **space O(n · 2ⁿ)** for the
`seen` set. At `n = 20` this is already 2·10⁷ states, at `n = 10^5` it does not exist.

**c. The key observation.** Because revisiting is allowed, a walk that enters any vertex of an
SCC can collect **the entire SCC** and then leave from any of its vertices. So the value of an
SCC is atomic, and the graph of SCCs is acyclic.

**d. Derivation.** Condense (Θ(V+E)); aggregate `w[C] = Σ value[v]` over `v ∈ C`; DP on the DAG
`best[C] = w[C] + max(best[D])` over successors `D`, evaluated in reverse topological order
(= increasing Tarjan id); answer `max_C best[C]`.

**e. Dry run** on `n = 7`, `adj = [[1],[2],[0,3],[4],[5],[3,6],[]]`,
`value = [1,1,1,5,5,5,100]`.

| stage | result |
|---|---|
| SCCs | `{0,1,2}` (cycle 0→1→2→0), `{3,4,5}` (cycle 3→4→5→3), `{6}` |
| Tarjan ids | `comp = [2,2,2,1,1,1,0]` — 6 popped first (id 0), then {3,4,5}, then {0,1,2} |
| component weights | `w[0] = 100`, `w[1] = 15`, `w[2] = 3` |
| condensation | `2 → 1` (from edge 2→3), `1 → 0` (from edge 5→6) |
| DP, `c = 0` | `best[0] = 100 + 0 = 100` (no successors) |
| DP, `c = 1` | `best[1] = 15 + best[0] = 115` |
| DP, `c = 2` | `best[2] = 3 + best[1] = 118` |
| answer | **118** |

Reading it back as a route: `0 → 1 → 2 → 0` (collect 3) `→ 3 → 4 → 5 → 3` (collect 15)
`→ 6` (collect 100). The DP never enumerated that route; it summed three component weights.

**f. Code.** The `max_value_walk` block in §3 is the solution; it is executed and cross-checked
there against the exhaustive `(node, mask)` search on 300 random graphs.

**g. Complexity.** **Time Θ(V+E)** — Tarjan is Θ(V+E); the aggregation is one pass over
vertices; building the condensation is one pass over edges with an O(1) `set.add` each; the DP
touches each condensation edge once. **Space Θ(V+E)** — `comp`, `w`, `best` are O(V), and the
condensation stores at most `E` edges.

## 5. Correctness / invariant proof

**The condensation is a DAG.** Suppose it had a cycle `C₁ → C₂ → … → Cₖ → C₁` with `k ≥ 2` and
the `Cᵢ` distinct. Each edge means some vertex of `Cᵢ` reaches some vertex of `C₍ᵢ₊₁₎`, and
within a component everything reaches everything, so every vertex of `C₁` reaches every vertex
of `C₂`, …, and back to `C₁`. Then `C₁ ∪ … ∪ Cₖ` is one strongly connected set, contradicting
maximality of the `Cᵢ`. ∎

**A walk entering an SCC collects all of it.** Let `C` be an SCC and `x, y ∈ C`. By definition
`x ⇝ y` and `y ⇝ x` inside `G`; more strongly, all those paths stay inside `C` (any vertex on a
path `x ⇝ y ⇝ x` is on a cycle through `x`, so it is in `C`). Hence there is a closed walk
through `x` visiting every vertex of `C` (concatenate `x ⇝ v ⇝ x` over all `v ∈ C`). Since
revisiting is permitted and value is collected once, that walk realises `w[C]`. ∎

**The DP is exhaustive and non-overlapping.** Every walk induces a sequence of distinct
components `C₁ → C₂ → … → Cₘ` (distinct because the condensation is acyclic, so a component
once left is never re-entered). Its value is at most `Σ w[Cᵢ]`, and by the previous paragraph
that bound is attained. So `max over walks = max over directed paths in the condensation of the
sum of weights`, which is exactly what the DP computes. The recurrence is exhaustive because
`best[C]` ranges over every successor and includes the "stop here" option via `default=0`; and
non-overlapping because each component appears at most once on a condensation path. ∎

**Why the loop order is right.** By §5c of Pattern 3, `C → D` implies `id(D) < id(C)`. So when
the loop reaches `c`, every `d ∈ cadj[c]` has `d < c` and `best[d]` is final. ∎

## 6. Common mistakes, with counterexamples

**M1 — DP on the original graph with a memoised DFS and a "cycle guard".** The natural
recurrence `best[v] = value[v] + max(best[w])` is circular on a cyclic graph, and the usual
patch — "if I re-enter a vertex already on the recursion stack, return 0" — computes something
that is *not the answer*: it computes the best **simple-ish** path, which cannot express "drive
round the cycle to collect it, then leave".

```python
def memo_dfs_wrong(n, adj, value):
    best = [None]*n
    def go(v, stack):
        if best[v] is not None:
            return best[v]
        if v in stack:
            return 0                       # "cycle guard" -- this is the bug
        stack.add(v)
        r = value[v] + max((go(w, stack) for w in adj[v]), default=0)
        stack.discard(v)
        best[v] = r
        return r
    return max(go(v, set()) for v in range(n))


def brute(n, adj, value):
    best = 0
    for s in range(n):
        seen = set(); st = [(s, 1 << s)]
        while st:
            v, mask = st.pop()
            if (v, mask) in seen: continue
            seen.add((v, mask))
            best = max(best, sum(value[i] for i in range(n) if mask >> i & 1))
            for w in adj[v]:
                st.append((w, mask | (1 << w)))
    return best


adj = [[1, 2], [0], []]                    # 0 <-> 1 is a 2-cycle; 0 -> 2 is a sink
value = [1, 1, 5]
print("memoised DFS with a cycle guard:", memo_dfs_wrong(3, adj, value),
      "   truth:", brute(3, adj, value))
assert brute(3, adj, value) == 7           # 0 -> 1 -> 0 -> 2 collects 1 + 1 + 5
assert memo_dfs_wrong(3, adj, value) == 6  # WRONG: it never re-enters 0, so it loses 1

import itertools
bad = 0
allpairs = [(u, v) for u in range(3) for v in range(3) if u != v]
for r in range(1, len(allpairs) + 1):
    for sub in itertools.combinations(allpairs, r):
        a = [[] for _ in range(3)]
        for u, v in sub:
            a[u].append(v)
        for val in itertools.product([1, 2, 5], repeat=3):
            if memo_dfs_wrong(3, [list(x) for x in a], list(val)) != brute(3, a, list(val)):
                bad += 1
print("over ALL 3-vertex digraphs x 27 value vectors, the memoised DFS is wrong", bad, "times")
assert bad > 0
```

Input `adj = [[1,2],[0],[]]`, `value = [1,1,5]`: correct **7** (`0 → 1 → 0 → 2`), memoised DFS
**6**. And it is not a rare edge case — the exhaustive sweep at the bottom counts how often it
fails across every 3-vertex digraph. Condensing removes the possibility entirely, because after
condensation the recurrence is on a DAG and there is nothing to guard against.

**M2 — forgetting to de-duplicate condensation edges when counting.** For `max` a repeated edge
is harmless; for "number of paths in the condensation" it multiplies counts. Use a `set`.

**M3 — assuming the condensation is connected.** It usually is not. `max(best)` over all
components, not `best[0]`.

**M4 — condensing when the problem forbids revisits.** "Longest **simple** path" is NP-hard and
condensation does not help: inside an SCC you may not be able to visit every vertex without
repeating. Read the statement: *"you may visit a node more than once"* is the licence.

## 7. Interview variations

- **Count nodes reachable from every node** ("celebrity component"): condense; the answer is
  non-empty iff exactly one component is a sink of the condensation, and then it is that
  component's size — check that all other components reach it (equivalently, that exactly one
  component has out-degree 0 *and* the condensation is a "funnel"). The standard version is:
  *"is there a vertex reachable from all others"* → exactly one component with out-degree 0 in
  the *reverse* sense; verify by one traversal.
- **Minimum edges to add for strong connectivity** — Pattern 3 §4.
- **Longest path with edge weights and cycles of positive weight** — infinite; report it. With
  non-positive cycles, condense and DP.
- **Counting the number of distinct SCC-level topological orders** — DP over subsets, only for
  tiny condensations.
- **Making a graph strongly connected by *orienting* undirected edges** (Robbins' theorem): an
  undirected connected graph has a strongly connected orientation **iff** it has no bridge.
  That is Pattern 1 wearing Pattern 4's clothes, and it is Codeforces 118E.

## 8. Practice problems — NO solutions

**Entry ticket**
- 1557. Minimum Number of Vertices to Reach All Nodes
- 802. Find Eventual Safe States

**Core**
- 2360. Longest Cycle in a Graph (Pattern 5, but SCC also solves it)
- 1129. Shortest Path with Alternating Colors (state product, useful contrast)

**Stretch**
- Codeforces 427C. Checkposts
- Codeforces 999E. Reachability from the Capital
- Codeforces 1000E. We Need More Bosses (bridge tree + diameter)
- Codeforces 118E. Bertown Roads (Robbins' theorem)
- SPOJ CAPCITY. Capital City

---

# Pattern 5 — Functional graphs

## 1. Intuition, no code

A **functional graph** is a directed graph in which every vertex has **exactly one** outgoing
edge — it is the graph of a function `f : V → V`. Recognise it from the *input type*: when a
problem hands you `edges` as a **list of integers** (not a list of lists), you have one.

The shape is completely forced, and knowing the shape is 90% of solving these:

> Every weakly connected component of a functional graph is **exactly one cycle, with trees
> rooted on the cycle's vertices, all edges pointing toward the cycle.**

Why: start anywhere and keep following the unique out-edge. With finitely many vertices you
must repeat one, and the first repeat closes a cycle. Everything else feeds into it. The picture
is the Greek letter ρ ("rho") — a tail leading into a loop, which is why Floyd's cycle-finding
is called the "rho method".

Consequences you get for free:

- The number of edges equals the number of vertices, so a functional graph is *never* a DAG
  (every component contains a cycle).
- `f` has an inverse image tree structure: `f⁻¹(v)` may be empty, one, or many.
- "Where do I end up after `k` steps" is answerable by binary lifting (Pattern 7) even though
  the graph is not a tree — the doubling table `up[k][v] = up[k-1][up[k-1][v]]` works for any
  function.
- The variant with `edges[i] = -1` allowed (LC 2360) is a **partial** function: some walks end
  instead of cycling.

## 2. Recognition — how to spot it

The input signature is the tell:

- `edges: List[int]` where `edges[i]` is a **single** node id (LC 2360, LC 2359, LC 2876);
- `nums` where the move is `i → (i + nums[i]) % n` (LC 457 Circular Array Loop);
- "each person has exactly one favourite" (LC 2127 Maximum Employees to Be Invited to a Meeting);
- `nxt[i]` / `parent[i]` arrays where a node can also be its own successor.

Then the questions are always one of: *longest cycle*, *is there a cycle through i*, *distance
from i to the cycle*, *where is i after k steps*, *meet-in-the-middle of two walkers*.

**Looks applicable but is not:**

- *A rooted tree given as a `parent[]` array* — that is a functional graph whose "cycle" is the
  root's self-loop (or `-1`). Every technique here applies, but LCA/binary lifting (Pattern 7)
  is the better frame when the structure is a tree.
- *"Each node has at most one **incoming** edge"* — that is the reverse functional graph; take
  the reverse and you are back here.
- *LC 684 Redundant Connection II* looks functional (each node one parent) but the question is
  about restoring a tree; the useful decomposition is "the node with two parents" plus cycle
  detection, not the rho structure.

## 3. Minimal template, derived from the invariant

The invariant: **each walk eventually enters exactly one cycle, and the cycle it enters is a
property of the walk's whole tail.** So a single linear-time sweep can process every vertex,
provided it can tell "I closed a cycle **in this walk**" from "I ran into a walk I did before".

Both facts are captured by two stamps:

- `visit_time[v]` — the global step counter when `v` was first seen (0 = never);
- `start_time[v]` — the step counter at which *the walk that first saw `v`* began.

Then, when the walk arrives at an already-visited `v`:

- if `start_time[v] == this walk's start`, we have closed a cycle **now**, and its length is
  `clock - visit_time[v]` — no second traversal, O(1);
- otherwise `v` belongs to an earlier walk; everything from `v` onward is already processed, so
  stop.

Each vertex is stamped once, so the total work is Θ(V) even though the outer loop runs `V`
times.

```python
def longest_cycle(edges):
    """LC 2360: edges[i] is i's single out-neighbour, or -1. Theta(n) time, Theta(n) space."""
    n = len(edges)
    visit_time = [0] * n            # 0 = never seen
    start_time = [0] * n            # the step at which the walk that first saw v began
    best = -1
    clock = 1
    for s in range(n):
        if visit_time[s]:
            continue
        walk_start = clock
        v = s
        while v != -1 and visit_time[v] == 0:
            visit_time[v] = clock
            start_time[v] = walk_start
            clock += 1
            v = edges[v]
        if v != -1 and start_time[v] == walk_start:      # closed a cycle within THIS walk
            best = max(best, clock - visit_time[v])
    return best


def longest_cycle_brute(edges):
    n = len(edges); best = -1
    for s in range(n):
        seen = {}; v, step = s, 0
        while v != -1 and v not in seen:
            seen[v] = step; step += 1; v = edges[v]
        if v != -1:
            best = max(best, step - seen[v])
    return best


import random
random.seed(2)
for _ in range(4000):
    n = random.randint(1, 10)
    edges = [random.choice([-1] + list(range(n))) for _ in range(n)]
    assert longest_cycle(edges) == longest_cycle_brute(edges), edges
print("longest_cycle == brute force on 4000 random (partial) functional graphs")
assert longest_cycle([3, 3, 4, 2, 3]) == 3
assert longest_cycle([2, -1, 3, 1]) == -1
print("LC 2360 samples ok")
```

Every line traces to the invariant: the outer `if visit_time[s]: continue` is "each vertex is
processed once"; the `while` is "follow the unique out-edge"; the two stamps are exactly the
two facts the invariant says you must distinguish.

## 4. Worked example — LC 2360 *Longest Cycle in a Graph*

**a. Problem.** A directed graph on `n` nodes where each node has **at most one** outgoing
edge: `edges[i]` is the node `i` points to, or `-1` if `i` has no outgoing edge. Return the
length of the longest cycle, or `-1` if there is none. Constraints: `2 <= n <= 10^5`,
`-1 <= edges[i] < n`, `edges[i] != i`.

**Thought process — what actually goes through your head, in order:**

1. *`edges` is a flat list of ints, and each node has at most one out-edge.* That single line
   fixes the structure before I think about the question at all: every component is a tail
   feeding into at most one cycle. In particular **cycles are vertex-disjoint** — no vertex can
   be on two cycles, because it has only one way out. That is going to matter.
2. *First idea: it is a directed graph, so run Tarjan and take the largest SCC of size ≥ 2.*
   Correct! And I would submit it. But it is ~35 lines with an on-stack flag and a
   reverse-topological subtlety, for a problem whose structure is far simpler. **Not killed by
   wrongness — killed by being disproportionate**, and disproportionate solutions are where
   bugs live under time pressure.
3. *Second idea: for every node, walk forward with a local `seen` dict and measure the cycle.*
   That is the brute force. Worst case a long path into a long cycle, walked from every start:
   `O(n²)` = 10¹⁰. **Killed by the constraints.**
4. *What makes the brute force quadratic is redoing work.* Each vertex's future is deterministic
   — one out-edge — so once a vertex is processed its answer never changes. I want a global
   `visited`. But the moment I add a global `visited`, I lose the ability to say "this repeat is
   my own cycle" versus "this repeat is someone else's earlier walk". That distinction is the
   whole problem.
5. *The fix, and the cue:* stamp **when** rather than **whether**. Keep the global step counter,
   record `visit_time[v]`, and additionally record which walk first saw `v`. Then "did I close
   my own cycle" is one integer comparison, and the cycle length is a subtraction. The cue that
   triggered it: *"I need to distinguish two kinds of 'already visited' " → replace the boolean
   with a timestamp.* That is the same move as `tin` in Part 0, and it is the single most
   reusable idea in this file.

**b. Brute force.** From every start, walk forward recording `step` in a local dict; on
revisiting `v`, the cycle length is `step - seen[v]`. **Time O(n²)** — the walk from each of the
`n` starts can be Θ(n) long (a path of `n/2` feeding a cycle of `n/2`); **space O(n)** for the
per-walk dict.

**c. The key observation.** Each vertex's forward walk is deterministic, so a vertex needs to be
*processed* once. A single global timestamp distinguishes "revisit inside the current walk"
(a new cycle) from "revisit of an earlier walk" (already handled), and turns the cycle length
into `clock − visit_time[v]`.

**d. Derivation.** From (c): one outer loop over unstamped vertices; one inner walk that stamps
`visit_time` and `start_time`; on stopping at a stamped `v`, report a cycle iff
`start_time[v] == walk_start`. Total stamps = `n`, so Θ(n).

**e. Dry run** on `edges = [3, 3, 4, 2, 3]` (expected answer 3).

| clock | walk_start | v | action | `visit_time` | `start_time` |
|---|---|---|---|---|---|
| 1 | 1 | 0 | stamp 0, go to `edges[0] = 3` | `0:1` | `0:1` |
| 2 | 1 | 3 | stamp 3, go to `edges[3] = 2` | `3:2` | `3:1` |
| 3 | 1 | 2 | stamp 2, go to `edges[2] = 4` | `2:3` | `2:1` |
| 4 | 1 | 4 | stamp 4, go to `edges[4] = 3` | `4:4` | `4:1` |
| 5 | 1 | 3 | already stamped; `start_time[3] = 1 == walk_start` → **cycle**, length `5 − 2 = 3` | | |
| 5 | 5 | 1 | new walk from 1: stamp 1, go to `edges[1] = 3` | `1:5` | `1:5` |
| 6 | 5 | 3 | already stamped; `start_time[3] = 1 ≠ 5` → not my cycle, stop | | |

Answer **3** — the cycle `3 → 2 → 4 → 3`. Note step 6: node 1's walk correctly *declines* to
report anything, because the cycle it ran into was already measured.

**f. Code.** The `longest_cycle` block in §3, executed and cross-checked against brute force on
4000 random inputs.

**g. Complexity.** **Time Θ(n)** — every vertex is stamped exactly once across all walks, and
each walk step does O(1) work; the outer loop's `continue` is O(1) per already-stamped vertex.
**Space Θ(n)** — two integer arrays; no recursion, no dict.

## 5. Correctness / invariant proof

**Structure.** Every vertex has out-degree ≤ 1, so from any `v` the forward walk is unique.
If it never hits `-1` it must repeat a vertex within `n` steps, and the first repeat closes a
cycle; every vertex before the cycle is on the "tail". Two distinct cycles cannot share a
vertex: a shared vertex would need two distinct out-edges. ∎

**Each cycle is reported exactly once.** Let `C` be a cycle and let `x` be the vertex of `C`
stamped first. The walk `W` that stamped `x` continues around `C` (deterministically) and
therefore stamps *all* of `C` — it cannot stop early, because stopping requires hitting a
stamped vertex, and the first stamped vertex it can hit is `x` itself. So `W` closes exactly at
`x` with `start_time[x] == W`'s start, and reports `clock − visit_time[x]` = the number of stamps
made since `x`, which is `|C|`. Any later walk reaching `C` hits a vertex with an older
`start_time` and reports nothing. ∎

**Length formula.** Between stamping `x` and returning to `x`, the clock advanced once per
stamped vertex, and exactly the vertices of `C` were stamped in that interval (the tail before
`x` was stamped earlier in the same walk, before `visit_time[x]`). Hence
`clock − visit_time[x] = |C|`. ∎

**Termination.** Each iteration of the inner `while` stamps a previously unstamped vertex, so
across the whole algorithm there are at most `n` iterations. ∎

## 6. Common mistakes, with counterexamples

**M1 — a single global `visited` boolean, reporting a cycle on any revisit.**

```python
def longest_cycle_ok(edges):
    n = len(edges); vt = [0]*n; st_ = [0]*n; best = -1; clock = 1
    for s in range(n):
        if vt[s]: continue
        ws = clock; v = s
        while v != -1 and vt[v] == 0:
            vt[v] = clock; st_[v] = ws; clock += 1; v = edges[v]
        if v != -1 and st_[v] == ws:
            best = max(best, clock - vt[v])
    return best

def longest_cycle_global_visited(edges):
    """BUG: no start-of-walk stamp, so a walk that runs into an OLD walk reports garbage."""
    n = len(edges); vt = [0]*n; best = -1; clock = 1
    for s in range(n):
        if vt[s]: continue
        v = s
        while v != -1 and vt[v] == 0:
            vt[v] = clock; clock += 1; v = edges[v]
        if v != -1:
            best = max(best, clock - vt[v])
    return best

E = [1, 2, 0, 2]                          # cycle 0->1->2->0, and 3 feeds into 2
print("edges", E, " correct:", longest_cycle_ok(E), " global-visited:", longest_cycle_global_visited(E))
assert longest_cycle_ok(E) == 3
assert longest_cycle_global_visited(E) == 3       # this input does NOT expose the bug

E2 = [-1, 0]                              # node 1 -> node 0, node 0 goes nowhere: NO cycle
print("edges", E2, " correct:", longest_cycle_ok(E2), " global-visited:", longest_cycle_global_visited(E2))
assert longest_cycle_ok(E2) == -1
assert longest_cycle_global_visited(E2) == 2      # WRONG: invents a cycle of length 2

E3 = [1, 0, 0]                            # 0 <-> 1 is a 2-cycle, 2 feeds into 0
print("edges", E3, " correct:", longest_cycle_ok(E3), " global-visited:", longest_cycle_global_visited(E3))
assert longest_cycle_ok(E3) == 2
assert longest_cycle_global_visited(E3) == 3      # WRONG: 3 is not a cycle length here

import random
random.seed(17)
bad = 0
for _ in range(20000):
    n = random.randint(2, 8)
    e = [random.choice([-1] + [x for x in range(n)]) for _ in range(n)]
    e = [-1 if e[i] == i else e[i] for i in range(n)]
    if longest_cycle_ok(e) != longest_cycle_global_visited(e):
        bad += 1
print("global-visited version disagreed on", bad, "of 20000 random inputs")
assert bad > 0
```

Two verified failures, both minimal. `edges = [-1, 0]` has **no cycle at all** (0 has no
out-edge) yet the global-visited version returns 2: the walk from 1 stops at the already-stamped
0 and subtracts two unrelated timestamps. `edges = [1, 0, 0]` has one cycle of length 2, and the
walk starting at 2 lands on the stamped 0 and reports 3 — a number that is not the length of any
cycle in the graph. The exhaustive sweep below counts how often this happens on random inputs.

**M2 — forgetting `edges[i] == -1`.** LC 2360 allows it; indexing `edges[-1]` in Python silently
reads the **last** element instead of raising, so the bug becomes a wrong answer rather than a
crash. Guard `v != -1` in the loop condition.

**M3 — using DFS colours (white/grey/black) recursively.** Correct in principle, but `n = 10^5`
and a path graph gives `RecursionError`. The timestamp sweep is iterative by construction.

**M4 — assuming every component has a cycle when `-1` is allowed.** With `-1` the graph is a
*partial* function and some components are pure trees. Return `-1` if no cycle was found.

## 7. Interview variations

- **"How far is each node from its cycle, and which cycle?"** — the general decomposition:

```python
def functional_decompose(f):
    """f[i] in [0,n). Returns (on_cycle, cycle_id, dist_to_cycle). Theta(n)."""
    n = len(f)
    colour = [0]*n                    # 0 white, 1 on the current path, 2 finished
    on_cycle = [False]*n
    cycle_id = [-1]*n
    dist = [0]*n
    ncyc = 0
    for s in range(n):
        if colour[s]:
            continue
        path = []
        v = s
        while colour[v] == 0:
            colour[v] = 1
            path.append(v)
            v = f[v]
        if colour[v] == 1:            # walked into our OWN path -> a new cycle starts at v
            k = path.index(v)
            for u in path[k:]:
                on_cycle[u] = True; cycle_id[u] = ncyc; dist[u] = 0
            ncyc += 1
            path = path[:k]
        for u in reversed(path):      # tails inherit from whatever they feed into
            cycle_id[u] = cycle_id[f[u]]
            dist[u] = dist[f[u]] + 1
        for u in path:
            colour[u] = 2
        for u in range(n):
            if colour[u] == 1:
                colour[u] = 2
    return on_cycle, cycle_id, dist


def functional_decompose_brute(f):
    n = len(f)
    on_cycle = [False]*n; cycle_id = [-1]*n; dist = [0]*n
    for s in range(n):
        v = s
        for _ in range(n + 1):
            v = f[v]                  # after n+1 steps we are certainly on a cycle
        members = {v}; w = f[v]
        while w != v:
            members.add(w); w = f[w]
        on_cycle[s] = s in members
    nid = 0
    for s in range(n):
        if on_cycle[s] and cycle_id[s] == -1:
            w = s
            while cycle_id[w] == -1:
                cycle_id[w] = nid; w = f[w]
            nid += 1
    for s in range(n):
        if not on_cycle[s]:
            d = 0; w = s
            while not on_cycle[w]:
                w = f[w]; d += 1
            dist[s] = d; cycle_id[s] = cycle_id[w]
    return on_cycle, cycle_id, dist


import random
random.seed(9)
for _ in range(2000):
    n = random.randint(1, 9)
    f = [random.randrange(n) for _ in range(n)]
    oc, ci, dd = functional_decompose(f)
    oc2, ci2, dd2 = functional_decompose_brute(f)
    assert oc == oc2 and dd == dd2, (f, oc, oc2, dd, dd2)
    p1, p2 = {}, {}
    for v in range(n):
        p1.setdefault(ci[v], set()).add(v)
        p2.setdefault(ci2[v], set()).add(v)
    assert {frozenset(s) for s in p1.values()} == {frozenset(s) for s in p2.values()}, f
print("functional_decompose == brute force on 2000 random maps (cycle membership, id, distance)")
```

- **LC 2127 Maximum Employees to Be Invited to a Meeting.** The famous hard one, and it is
  exactly this decomposition: cycles of length ≥ 3 can be seated whole (sum their sizes), and
  mutual pairs (2-cycles) can each be extended by the two longest chains feeding them, which is
  `dist` computed on the reverse graph. Knowing the rho structure is what makes it tractable.
- **"Where am I after `k` steps?"** — binary lifting on `f` (Pattern 7 §7). Works because `f` is
  a function, not because the graph is a tree.
- **Floyd's tortoise and hare** — O(1) space cycle detection in a functional graph, when you
  may not allocate an array (linked-list cycle problems, LC 287 Find the Duplicate Number).
  Same structure, different resource constraint.
- **LC 457 Circular Array Loop** — a functional graph in disguise, with the extra rule that the
  cycle must be direction-consistent and of length > 1.

## 8. Practice problems — NO solutions

**Entry ticket**
- 141. Linked List Cycle
- 202. Happy Number
- 287. Find the Duplicate Number

**Core**
- 2360. Longest Cycle in a Graph
- 457. Circular Array Loop
- 2359. Find Closest Node to Given Two Nodes
- 565. Array Nesting

**Stretch**
- 2127. Maximum Employees to Be Invited to a Meeting
- 2876. Count Visited Nodes in a Directed Graph
- Codeforces 22E. Scheme
- Codeforces 1020B. Badge
---

# Pattern 6 — Euler path and circuit (Hierholzer)

## 1. Intuition, no code

An **Euler path** uses every edge of the graph **exactly once**. An **Euler circuit** is an
Euler path that ends where it started. (Contrast: Hamiltonian visits every *vertex* once and is
NP-hard. Euler is about **edges** and is linear. Reading "vertex" when the problem says "edge"
is the single most expensive misread in this area.)

**Existence is a degree condition,** and the reason is a conservation argument. Walk along the
path. Every time you *pass through* a vertex you consume two of its edges — one in, one out. So
every vertex must have even degree, except possibly the two endpoints, which are entered once
more or left once more than they are balanced.

- **Undirected:** an Euler circuit exists iff every vertex has **even** degree and all edges lie
  in one connected component. An Euler path exists iff **exactly 0 or 2** vertices have odd
  degree (2 odd ⇒ the path must start at one and end at the other).
- **Directed:** an Euler circuit exists iff `outdeg(v) == indeg(v)` for every `v`, and all edges
  lie in one component of the underlying undirected graph. An Euler path exists iff exactly one
  vertex has `outdeg − indeg = +1` (the start), exactly one has `−1` (the end), and all others
  are balanced.

**Building one: why greedy fails and Hierholzer works.** The naive idea — start walking, take
any unused edge, stop when stuck — is wrong, and it fails *silently*: it returns a short walk,
not an error. Concretely, in a triangle `0-1-2` with a pendant edge `0-3`, starting at `0` and
happening to take `0-3` first leaves you at `3` with three edges unused.

Hierholzer's fix is a change of perspective. Do not try to build the path in order. Instead:

> Walk forward on any unused edge until stuck. **Being stuck is not a failure — it is
> information**: in a graph satisfying the degree condition, you can only get stuck at the
> designated end vertex. So retire that vertex to the output and back up. Whenever the vertex
> you back up to still has unused edges, walk forward again from there.

The retired vertices, **reversed**, are an Euler path. The reason is that backing up and
walking again *splices a detour into the middle of the walk at exactly the right place*, and
the post-order (retire on the way back) performs that splice automatically, with no list
surgery.

## 2. Recognition — how to spot it

The signal is the phrase **"use every X exactly once"** where X is an *edge-like* object:

- "use all the tickets exactly once" (LC 332 — a ticket is a directed edge);
- "traverse every road/bridge/corridor once";
- "a sequence in which every length-`n` string over a `k`-symbol alphabet appears exactly once"
  (de Bruijn, LC 753 — the strings are the *edges*);
- "reconstruct the original sequence from all its overlapping `k`-mers" (genome assembly);
- "domino chain using every domino".

A second, sneakier signal: **the answer's length is `E + 1`**. If a problem tells you the output
must have exactly `len(input) + 1` items, it is telling you every input item is an edge used
once.

**Looks applicable but is not:**

- *"Visit every **node** exactly once"* — Hamiltonian path, NP-hard; use bitmask DP for `n ≤ 20`
  (file 24) or backtracking.
- *"Find the shortest route that traverses every edge, repeats allowed"* — that is the **Chinese
  Postman** problem: pair up the odd-degree vertices by shortest paths and add duplicate edges.
  Euler is the special case where zero duplicates are needed.
- *"Visit all cells of a grid"* — a Hamiltonian question on the grid graph, not Euler.
- LC 2097 *Valid Arrangement of Pairs* **is** Euler (directed), despite reading like a sorting
  problem — the pairs are edges.

## 3. Minimal template, derived from the invariant

The invariant Hierholzer maintains:

> The `stack` always holds a walk from the start vertex to the current vertex, using only
> unused edges; `circuit` holds a **suffix** of the final answer, in reverse.

Each line follows:

1. **`stack = [start]`, `circuit = []`.** The walk is trivially valid.
2. **If the top vertex has an unused edge, take it and push the far endpoint.** The walk extends;
   the invariant is preserved. *Which* edge does not matter for correctness (only for
   tie-breaking, §7).
3. **If the top vertex has no unused edge, pop it onto `circuit`.** Claim: the popped vertex can
   never need to be extended again, so appending it to a suffix that is already final keeps
   `circuit` a valid suffix. (Proof in §5.)
4. **Reverse `circuit` at the end.** It was built end-first.
5. **Mark edges used, never vertices.** A vertex is visited as many times as its degree allows.
6. **Never rewind the "next unused edge" pointer.** Either destroy the adjacency list with
   `pop()` (directed, simple) or keep a per-vertex index `ptr[v]` that only advances (undirected
   with edge ids). This is what makes the algorithm linear instead of quadratic: each adjacency
   entry is examined O(1) times amortised.

```python
from collections import defaultdict

def hierholzer_directed(adj, start):
    """adj: dict node -> list of out-neighbours; DESTROYED. Returns the vertex sequence."""
    stack = [start]
    circuit = []
    while stack:
        v = stack[-1]
        if adj[v]:
            stack.append(adj[v].pop())     # rule 2: any unused edge; pop() never rewinds
        else:
            circuit.append(stack.pop())    # rule 3: stuck -> retire
    circuit.reverse()                      # rule 4
    return circuit


def hierholzer_undirected(n, edges, start):
    """Undirected multigraph with edge ids. ptr[v] only advances (rule 6)."""
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    used = [False] * len(edges)             # rule 5: mark EDGES
    ptr = [0] * n
    stack = [start]; circuit = []
    while stack:
        v = stack[-1]
        while ptr[v] < len(adj[v]) and used[adj[v][ptr[v]][1]]:
            ptr[v] += 1                     # skip edges consumed from the other end
        if ptr[v] == len(adj[v]):
            circuit.append(stack.pop())
        else:
            w, eid = adj[v][ptr[v]]
            used[eid] = True
            stack.append(w)
    circuit.reverse()
    return circuit


def euler_kind_undirected(n, edges):
    """'circuit' | 'path' | 'none'."""
    deg = [0]*n
    adj = defaultdict(list)
    for u, v in edges:
        deg[u] += 1; deg[v] += 1
        adj[u].append(v); adj[v].append(u)
    nz = [v for v in range(n) if deg[v] > 0]
    if not nz:
        return "circuit"                    # the empty walk
    seen = {nz[0]}; st = [nz[0]]
    while st:
        x = st.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y); st.append(y)
    if any(v not in seen for v in nz):
        return "none"                       # edges live in more than one component
    odd = sum(1 for v in nz if deg[v] % 2)
    return "circuit" if odd == 0 else ("path" if odd == 2 else "none")


def naive_greedy_undirected(n, edges, start):
    """Walk forward on the first unused edge; stop when stuck. NO backtracking."""
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    used = [False]*len(edges)
    walk = [start]; v = start
    while True:
        nxt = None
        for w, eid in adj[v]:
            if not used[eid]:
                nxt = (w, eid); break
        if nxt is None:
            return walk
        used[nxt[1]] = True
        v = nxt[0]; walk.append(v)


def valid_euler_undirected(n, edges, walk):
    if len(walk) != len(edges) + 1:
        return False
    pool = defaultdict(int)
    for u, v in edges:
        pool[(min(u, v), max(u, v))] += 1
    for a, b in zip(walk, walk[1:]):
        k = (min(a, b), max(a, b))
        if pool[k] == 0:
            return False
        pool[k] -= 1
    return all(c == 0 for c in pool.values())


E = [(0, 3), (0, 1), (1, 2), (2, 0)]        # triangle 0-1-2 plus the pendant edge 0-3
print("existence:", euler_kind_undirected(4, E))
g = naive_greedy_undirected(4, E, 0)
h = hierholzer_undirected(4, E, 0)
print("naive greedy from 0:", g, "-> used", len(g) - 1, "of", len(E), "edges")
print("Hierholzer  from 0:", h, "-> valid:", valid_euler_undirected(4, E, h))
assert g == [0, 3]                          # stuck at 3 with three edges unused
assert valid_euler_undirected(4, E, h)


import random
random.seed(21)
ok = 0
for _ in range(2000):
    n = random.randint(2, 7)
    edges = []; cur = 0
    for _ in range(random.randint(2, 12)):          # a random closed walk is Eulerian
        nxt = random.randrange(n)
        if nxt != cur:
            edges.append((cur, nxt)); cur = nxt
    if cur != 0:
        edges.append((cur, 0))
    if not edges or euler_kind_undirected(n, edges) != "circuit":
        continue
    w = hierholzer_undirected(n, edges, edges[0][0])
    assert valid_euler_undirected(n, edges, w), (n, edges, w)
    assert w[0] == w[-1] == edges[0][0]
    ok += 1
print(f"Hierholzer produced a valid Euler circuit on {ok} random Eulerian multigraphs")
```

The greedy output `[0, 3]` is the counterexample in full: it used **1** of 4 edges and returned
without complaint.

## 4. Worked example — LC 332 *Reconstruct Itinerary*

**a. Problem.** `tickets[i] = [from_i, to_i]` are airline tickets. Reconstruct the itinerary in
order; it must begin at `"JFK"` and **use all the tickets exactly once**. If several valid
itineraries exist, return the one that is **lexicographically smallest** when read as a single
list of strings. The input is guaranteed to have at least one valid itinerary. Constraints:
`1 <= tickets.length <= 300`, airport codes are 3 uppercase letters.

**Thought process — what actually goes through your head, in order:**

1. *"Use all the tickets exactly once" and the output has `len(tickets)+1` airports.* Each
   ticket is a **directed edge**; the itinerary is a walk using every edge once. That is an
   Euler **path** in a directed multigraph, starting at a prescribed vertex. Note what is *not*
   said: nothing about visiting each airport once — airports repeat freely. The "exactly once"
   attaches to tickets.
2. *First idea: backtracking. Try tickets in sorted order, recurse, undo on failure; the first
   complete itinerary found is lexicographically smallest.* This is correct and it is what most
   people write. But the worst case is exponential: with many parallel tickets between a few
   airports, the search re-explores enormous numbers of dead ends. At `len(tickets) = 300` it
   is a gamble. **Not killed by wrongness — killed by having no bound I can defend.**
3. *Second idea: greedily take the smallest available ticket each time.* Fails, and I can build
   the failure without much thought: `JFK→A`, `A→JFK`, `JFK→B`. Greedy from JFK takes `JFK→A`
   (A < B), then `A→JFK`, then `JFK→B`, ending at B — that one happens to work. Change it to
   `JFK→B`, `B→JFK`, `JFK→A` with only the pendant `A` having no outgoing ticket: greedy takes
   `JFK→A` first, gets stuck at A with two tickets unused. **Killed by a concrete input** — and
   this is exactly the greedy failure from §1.
4. *So: getting stuck early is the enemy.* And here is the reframe that solves it. In an Euler
   path the place you get stuck is *forced* — it is the unique end vertex. So getting stuck is
   not an error to avoid, it is a signal that the current vertex is **finished** and belongs at
   the end of whatever remains. Retire it and back up. That is Hierholzer, and it converts the
   backtracking search into a linear post-order.
5. *Where does "lexicographically smallest" go?* Nowhere special: keep each airport's
   destinations sorted and always take the smallest unused one. The post-order handles the
   dead ends, and §5 argues why smallest-first still yields the lexicographically smallest
   overall itinerary. The cue that fired the whole thing: **"use every edge exactly once" +
   "greedy gets stuck" → Hierholzer, and the stuck vertex is the answer's tail.**
6. *Implementation detail worth planning before typing:* I want "take the smallest" to be O(1).
   Sorting each list ascending and using `pop(0)` is O(k) per removal. Sorting **descending**
   and using `pop()` is O(1). So: `sorted(tickets, reverse=True)` when building, then `pop()`.

**b. Brute force.** Backtracking over tickets in sorted order, returning the first complete
itinerary. **Time O(E!)** in the worst case (every ordering of the tickets may be tried);
**space O(E)** for the recursion and the used-flags. Correct, and unusable as a guarantee.

**c. The key observation.** In a graph that admits an Euler path from `JFK`, the walk can only
get stuck at the unique terminal vertex. Therefore a vertex with no remaining out-edges is
final: it can be appended to the *end* of the answer and never revisited. Building the answer
back-to-front removes the need to backtrack at all.

**d. Derivation.** Sort each adjacency list descending so `pop()` yields the smallest unused
destination. Push `JFK`. Repeat: while the top vertex has out-edges, follow one and push;
otherwise pop it onto `route`. Reverse `route`. Every edge is popped from an adjacency list
exactly once, so the loop runs `E + 1` times in total (plus `E` pushes) — Θ(E) after the
Θ(E log E) sort.

**e. Dry run** on `tickets = [["JFK","SFO"],["JFK","ATL"],["SFO","ATL"],["ATL","JFK"],["ATL","SFO"]]`.
Adjacency after descending sort: `JFK: [SFO, ATL]`, `SFO: [ATL]`, `ATL: [SFO, JFK]`
(so `pop()` gives ATL from JFK, ATL from SFO, JFK from ATL).

| step | stack | adjacency remaining | route |
|---|---|---|---|
| 0 | `[JFK]` | JFK:[SFO,ATL] SFO:[ATL] ATL:[SFO,JFK] | `[]` |
| 1 | `[JFK, ATL]` | JFK:[SFO] | `[]` |
| 2 | `[JFK, ATL, JFK]` | ATL:[SFO] | `[]` |
| 3 | `[JFK, ATL, JFK, SFO]` | JFK:[] | `[]` |
| 4 | `[JFK, ATL, JFK, SFO, ATL]` | SFO:[] | `[]` |
| 5 | `[JFK, ATL, JFK, SFO, ATL, SFO]` | ATL:[] | `[]` |
| 6 | SFO stuck → pop | | `[SFO]` |
| 7 | ATL stuck → pop | | `[SFO, ATL]` |
| 8 | SFO stuck → pop | | `[SFO, ATL, SFO]` |
| 9 | JFK stuck → pop | | `[SFO, ATL, SFO, JFK]` |
| 10 | ATL stuck → pop | | `[SFO, ATL, SFO, JFK, ATL]` |
| 11 | JFK stuck → pop | | `[SFO, ATL, SFO, JFK, ATL, JFK]` |
| — | reverse | | **`[JFK, ATL, JFK, SFO, ATL, SFO]`** |

Steps 6–11 are the whole idea: nothing was ever undone, and the dead end at step 6 became the
*last* airport rather than a failure.

**f. Code.**

```python
from collections import defaultdict

def findItinerary(tickets):
    """LC 332 — lexicographically smallest Euler path from JFK."""
    adj = defaultdict(list)
    for a, b in sorted(tickets, reverse=True):    # reverse sort so pop() yields the SMALLEST
        adj[a].append(b)
    stack = ["JFK"]; route = []
    while stack:
        while adj[stack[-1]]:                     # walk forward while you can
            stack.append(adj[stack[-1]].pop())
        route.append(stack.pop())                 # stuck: this airport is final
    return route[::-1]


def itinerary_brute(tickets):
    """Enumerate every Euler path from JFK; return the lexicographically smallest."""
    adj = defaultdict(list)
    for a, b in tickets:
        adj[a].append(b)
    for k in adj:
        adj[k].sort()
    m = len(tickets); best = None; path = ["JFK"]
    def rec(v, used):
        nonlocal best
        if used == m:
            if best is None or path < best:
                best = path[:]
            return
        for i, w in enumerate(adj[v]):
            if w is None:
                continue
            adj[v][i] = None
            path.append(w)
            rec(w, used + 1)
            path.pop()
            adj[v][i] = w
    rec("JFK", 0)
    return best


assert findItinerary([["MUC","LHR"],["JFK","MUC"],["SFO","SJC"],["LHR","SFO"]]) \
       == ["JFK","MUC","LHR","SFO","SJC"]
assert findItinerary([["JFK","SFO"],["JFK","ATL"],["SFO","ATL"],["ATL","JFK"],["ATL","SFO"]]) \
       == ["JFK","ATL","JFK","SFO","ATL","SFO"]

import random
random.seed(33)
codes = ["JFK", "AAA", "BBB", "CCC", "DDD"]
tested = 0
for _ in range(4000):
    tickets = []; cur = "JFK"
    for _ in range(random.randint(1, 6)):          # a random closed walk from JFK
        nxt = random.choice(codes)
        tickets.append([cur, nxt]); cur = nxt
    if cur != "JFK":
        tickets.append([cur, "JFK"])
    got = findItinerary([t[:] for t in tickets])
    want = itinerary_brute([t[:] for t in tickets])
    assert got == want, (tickets, got, want)
    tested += 1
print(f"LC 332 Hierholzer == lexicographically-smallest brute force on {tested} random inputs")
```

**g. Complexity.** **Time Θ(E log E)** — the sort dominates; the Hierholzer loop itself is Θ(E)
because every edge is `pop()`ed exactly once and every vertex is pushed at most once per
incident edge. **Space Θ(E)** — the adjacency lists hold `E` destinations, the stack holds at
most `E + 1` airports, and `route` holds exactly `E + 1`.

## 5. Correctness / invariant proof

**Existence, undirected.** *(Necessity)* Traverse an Euler circuit. Each visit to a vertex uses
two incident edges (arrive, leave); the start/end vertex uses one at the start and one at the
end. Every edge is used once, so each vertex's degree is twice its number of visits: even. For a
path, the two endpoints get one unmatched edge each: odd. *(Sufficiency)* is exactly what
Hierholzer constructs, below.

**Hierholzer terminates with a full Euler path.** Assume the degree condition holds and all
edges are in one component; start at the required start vertex `s` (the odd-degree one, or any
non-isolated vertex if all are even).

- *Getting stuck can only happen at the designated end.* Consider the moment the walk is at
  vertex `v ≠ end` with no unused edges. The walk has entered `v` some number of times and left
  the same number minus one (it is there now), so it has used an **odd** number of `v`'s edges.
  But `deg(v)` is even (v is neither start nor end), so at least one edge remains. Contradiction.
  Hence the first "stuck" happens at `end` (which equals `s` for a circuit).
- *The splice is correct.* When the top of the stack is popped onto `circuit`, the vertices
  still on the stack form a walk from `s` to that point. If the new top has unused edges, the
  algorithm walks a **closed** sub-walk from it (by the same parity argument, a walk started at
  a vertex whose remaining degrees are all even can only get stuck where it started). Reversing
  at the end places that closed sub-walk exactly at the position of its start vertex — which is
  what "splicing a cycle into a circuit" means.
- *All edges are used.* Suppose some edge `(x,y)` is unused at the end. `x` was popped, so at
  that time `x` had no unused edges — but `(x,y)` was unused, contradiction, **unless** `x` was
  never reached at all, which contradicts connectivity of the edge set. ∎

**Amortised linearity.** Each adjacency entry is consumed at most once (`pop()`) or skipped at
most once (`ptr[v]` never decreases). So the total work is Θ(V + E), regardless of how many
times a vertex is pushed. Removing the pointer and rescanning `adj[v]` from index 0 each time
turns this into Θ(V·E).

**Lexicographic minimality (LC 332).** Claim: taking the smallest available out-edge at every
step yields the lexicographically smallest Euler path from `JFK`.

*Sketch.* Let `P` be the produced itinerary and `Q` any valid itinerary, and let `i` be the first
index where they differ. Both share the prefix `p₀ … p_{i-1}`, so both have the same set of
remaining tickets at that point, and the algorithm chose the smallest available destination, so
`P[i] <= Q[i]`. Hence `P <= Q`. The step that needs care is *"the algorithm's choice at index i
is really the smallest available"* — that is true because Hierholzer never revisits a decision,
and a vertex is retired only when it has no tickets at all, so no destination is ever skipped.
The claim is verified exhaustively against the brute force above on 4000 random inputs; that is
the level of confidence to have in an interview, where the full exchange argument is more than
anyone wants to hear.

## 6. Common mistakes, with counterexamples

**M1 — the greedy walk.** Verified in §3: triangle `0-1-2` plus pendant `0-3`, starting at `0`,
returns `[0, 3]` — one of four edges. There is no error signal.

**M2 — marking vertices visited instead of edges.**

```python
from collections import defaultdict

def itinerary_ok(tickets):
    adj = defaultdict(list)
    for a, b in sorted(tickets, reverse=True):
        adj[a].append(b)
    stack = ["JFK"]; route = []
    while stack:
        while adj[stack[-1]]:
            stack.append(adj[stack[-1]].pop())
        route.append(stack.pop())
    return route[::-1]

def itinerary_visited_vertices(tickets):
    """BUG: a 'seen' set of AIRPORTS. Airports may legitimately repeat."""
    adj = defaultdict(list)
    for a, b in sorted(tickets):
        adj[a].append(b)
    route = ["JFK"]; seen = {"JFK"}; v = "JFK"
    while True:
        nxt = None
        for w in adj[v]:
            if w not in seen:
                nxt = w; break
        if nxt is None:
            return route
        seen.add(nxt); route.append(nxt); v = nxt

T = [["JFK","SFO"],["JFK","ATL"],["SFO","ATL"],["ATL","JFK"],["ATL","SFO"]]
print("correct :", itinerary_ok([t[:] for t in T]))
print("vertex-visited:", itinerary_visited_vertices([t[:] for t in T]))
assert itinerary_ok([t[:] for t in T]) == ["JFK","ATL","JFK","SFO","ATL","SFO"]
assert itinerary_visited_vertices([t[:] for t in T]) == ["JFK", "ATL", "SFO"]
```

Correct: 6 airports (5 tickets + 1). The vertex-visited version returns 3 airports and stops,
because `JFK` "was already visited". Every Euler problem where the answer revisits a vertex
breaks this way.

**M3 — using `pop(0)` on a sorted-ascending list.** Correct output, but `list.pop(0)` is Θ(k),
turning the algorithm into Θ(E²) — at `E = 300` invisible, at `E = 10^5` fatal. Sort descending
and `pop()` from the end, or use a `deque`.

**M4 — resetting the scan pointer.**

```python
def hierholzer_ptr(n, edges, start, reset_ptr):
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u].append((v, i)); adj[v].append((u, i))
    used = [False]*len(edges); ptr = [0]*n
    stack = [start]; circuit = []
    steps = 0
    while stack:
        v = stack[-1]
        if reset_ptr:
            ptr[v] = 0                                  # BUG: rescan from the beginning
        while ptr[v] < len(adj[v]) and used[adj[v][ptr[v]][1]]:
            ptr[v] += 1; steps += 1
        if ptr[v] == len(adj[v]):
            circuit.append(stack.pop())
        else:
            w, eid = adj[v][ptr[v]]
            used[eid] = True
            stack.append(w)
        steps += 1
    return circuit[::-1], steps

# a big even-degree "flower": many triangles sharing vertex 0
edges = []
for k in range(1, 300):
    edges += [(0, 2*k - 1), (2*k - 1, 2*k), (2*k, 0)]
a, sa = hierholzer_ptr(600, edges, 0, False)
b, sb = hierholzer_ptr(600, edges, 0, True)
assert a == b                                            # same answer...
print("edges:", len(edges), " with an advancing pointer:", sa, "steps;  resetting it:", sb, "steps")
assert sb > 40 * sa                                      # ...but a different complexity class
```

Same output, ~40× the work at only 897 edges, and the ratio grows linearly with the degree of
the hub vertex. This is the difference between Θ(V+E) and Θ(V·E).

**M5 — not checking existence.** Hierholzer on a graph with no Euler path returns *something* —
a walk shorter than `E+1`. Always check the degree condition first, or assert
`len(circuit) == E + 1` after.

**M6 — choosing the wrong start for a directed Euler *path*.** It must be the vertex with
`outdeg − indeg = 1`. Starting anywhere else on a path-only graph yields a truncated walk.

## 7. Interview variations

- **Directed Euler path with the start not given.** Compute `outdeg − indeg`; start at the `+1`
  vertex if one exists, otherwise at any vertex with an out-edge.

```python
from collections import defaultdict

def euler_path_directed(n, edges):
    """Vertex sequence of an Euler path/circuit, or None if none exists."""
    outd = [0]*n; ind = [0]*n
    g = defaultdict(list); und = defaultdict(list)
    for u, v in edges:
        g[u].append(v); outd[u] += 1; ind[v] += 1
        und[u].append(v); und[v].append(u)
    if not edges:
        return []
    nz = [v for v in range(n) if outd[v] or ind[v]]
    seen = {nz[0]}; st = [nz[0]]
    while st:                                        # all edges in ONE underlying component
        x = st.pop()
        for y in und[x]:
            if y not in seen:
                seen.add(y); st.append(y)
    if any(v not in seen for v in nz):
        return None
    plus  = [v for v in range(n) if outd[v] - ind[v] == 1]
    minus = [v for v in range(n) if ind[v] - outd[v] == 1]
    if any(abs(outd[v] - ind[v]) > 1 for v in range(n)) or len(plus) > 1 or len(plus) != len(minus):
        return None
    start = plus[0] if plus else edges[0][0]
    stack = [start]; circuit = []
    while stack:
        v = stack[-1]
        if g[v]:
            stack.append(g[v].pop())
        else:
            circuit.append(stack.pop())
    circuit.reverse()
    return circuit if len(circuit) == len(edges) + 1 else None


def brute_euler_directed(n, edges):
    m = len(edges)
    for start in range(n):
        path = [start]; used = [False]*m
        def rec(v, k):
            if k == m: return True
            for i, (a, b) in enumerate(edges):
                if not used[i] and a == v:
                    used[i] = True; path.append(b)
                    if rec(b, k+1): return True
                    path.pop(); used[i] = False
            return False
        if rec(start, 0):
            return path
    return None


import random
from collections import defaultdict as dd
random.seed(111)
agree = 0
for _ in range(3000):
    n = random.randint(1, 5)
    edges = [(random.randrange(n), random.randrange(n)) for _ in range(random.randint(1, 6))]
    got = euler_path_directed(n, list(edges))
    want = brute_euler_directed(n, edges)
    assert (got is None) == (want is None), (n, edges, got, want)
    if got is not None:
        pool = dd(int)
        for e in edges: pool[e] += 1
        for a, b in zip(got, got[1:]):
            assert pool[(a, b)] > 0, (n, edges, got)
            pool[(a, b)] -= 1
        assert all(c == 0 for c in pool.values())
        agree += 1
print(f"directed Euler existence matches brute force on 3000 graphs; {agree} valid paths built")
```

- **LC 753 Cracking the Safe** — de Bruijn sequences, the prettiest disguise Euler wears.

  *The modelling.* You need a string in which **every** length-`n` password over a `k`-symbol
  alphabet appears as a substring, and you want it as short as possible. Make each password an
  **edge**: vertices are the `k^(n-1)` strings of length `n-1`, and appending symbol `d` to
  vertex `p` is the edge `p → (p + d)[1:]`, labelled by the password `p + d`. Every vertex has
  out-degree `k` and in-degree `k`, so an Euler **circuit** exists; traversing it uses every
  password exactly once, and consecutive passwords overlap in `n-1` symbols. The resulting
  string has length `k^n + n − 1`, which is optimal because each of the `k^n` passwords needs
  its own starting position and the last one needs `n−1` more characters.

```python
def crackSafe(n, k):
    """LC 753 — a de Bruijn sequence B(k, n) via an Euler circuit on (n-1)-grams."""
    if n == 1:
        return "".join(str(d) for d in range(k))
    start = "0" * (n - 1)
    nxt = {}                                   # nxt[node] = how many symbols already used there
    stack = [start]; order = []
    while stack:
        node = stack[-1]
        d = nxt.setdefault(node, 0)
        if d < k:
            nxt[node] = d + 1
            stack.append((node + str(d))[1:])  # follow edge labelled node+str(d)
        else:
            order.append(stack.pop())
    order.reverse()
    return start + "".join(node[-1] for node in order[1:])


from itertools import product
def check_debruijn(s, n, k):
    if len(s) != k**n + n - 1:
        return False
    got = {s[i:i+n] for i in range(len(s) - n + 1)}
    want = {"".join(p) for p in product("".join(str(d) for d in range(k)), repeat=n)}
    return got == want

for n in range(1, 5):
    for k in range(1, 5):
        if k**n > 4000:
            continue
        s = crackSafe(n, k)
        assert check_debruijn(s, n, k), (n, k, s)
print("LC 753: every k^n password appears, length is exactly k^n + n - 1, for all n,k <= 4")
print("  crackSafe(2,2) =", crackSafe(2, 2), "   crackSafe(3,2) =", crackSafe(3, 2))
```

- **LC 2097 Valid Arrangement of Pairs** — the same code with `start` chosen by the `+1` degree
  rule; nothing else changes.
- **Chinese Postman.** If `2t` vertices have odd degree, find a minimum-weight perfect matching
  on those `t` pairs using all-pairs shortest paths, duplicate those paths' edges, and the
  graph becomes Eulerian. For `t ≤ 8` do it with bitmask DP (file 24).
- **Counting Euler circuits** — the BEST theorem (`ec(G) = t_w(G) · Π (deg⁺(v) − 1)!`), a
  determinant computation. Know the name; nobody will ask you to code it.
- **"Is the Euler circuit unique?"** — iff every vertex has degree 2 in the undirected case.

## 8. Practice problems — NO solutions

**Entry ticket**
- 797. All Paths From Source to Target
- 1436. Destination City

**Core**
- 332. Reconstruct Itinerary
- 2097. Valid Arrangement of Pairs
- 753. Cracking the Safe

**Stretch**
- 1591. Strange Printer II (not Euler — included so you practise *rejecting* the pattern)
- UVa 10054. The Necklace (undirected Euler circuit, classic)
- UVa 10441. Catenyms (directed Euler path with lexicographic tie-breaking)
- Codeforces 508D. Tanya and Password (Euler path on 2-grams)

---

# Pattern 7 — LCA and binary lifting

## 1. Intuition, no code

Two questions on a rooted tree, both asked many times:

- **kth ancestor:** who is `k` levels above `v`?
- **LCA:** what is the deepest vertex that is an ancestor of both `u` and `v`?

Walking up one step at a time costs O(depth), which is O(n) on a path-shaped tree and O(n·q)
over `q` queries. Too slow the moment `n` and `q` are both 10⁵.

The fix is the **doubling** idea, and it is the same idea as fast exponentiation and as sparse
tables. Precompute, for every vertex, its ancestor `2⁰` levels up, `2¹` levels up, `2²` levels
up, … There are only `log n` such levels, and each one is computed from the previous in O(1) per
vertex:

> **`up[k][v] = up[k-1][up[k-1][v]]`** — "go up `2^(k-1)`, then go up `2^(k-1)` again".

That single line is the whole data structure. Once built:

- **kth ancestor**: write `k` in binary and take one jump per set bit. `k = 13 = 1101₂` means
  jump 8, then 4, then 1. At most `log n` jumps.
- **LCA**: first bring the deeper vertex up to the shallower one's depth (a kth-ancestor query).
  Now both are at the same depth. Then, from the largest power down, jump both **only when the
  destinations still differ** — because "still differ" means "we have not overshot past the
  LCA". After all powers, the two are the LCA's children, so the answer is `up[0][u]`.

Why "jump only while they differ"? Because that is a *safe-move* greedy: after each safe jump
the remaining distance to the LCA is smaller than the jump we just declined, so the binary
representation of that remaining distance is being built from the top down. It is binary search
on the ancestor chain, expressed as bit decomposition.

## 2. Recognition — how to spot it

You need lifting when **all** of these hold:

1. the structure is a **tree** (or any function `v → parent(v)`, including a functional graph);
2. the queries are about **ancestors, depth, or paths between two nodes**;
3. there are **many** queries — the constraints mention `q` or the problem is a class with a
   `query` method.

Literal phrases: "kth ancestor", "the lowest common ancestor", "distance between nodes `a` and
`b`", "the minimum edge on the path between", "for each query", "up to 5·10⁴ calls".

**Looks applicable but is not:**

- **LC 236 Lowest Common Ancestor of a Binary Tree.** One query, tree given as node pointers.
  The answer is a 6-line recursion: return the node if it is `p` or `q`, else recurse both
  sides; if both sides return non-null, this node is the LCA. Building a lifting table for a
  single query is strictly more code and more time (O(n log n) build to answer one O(n)
  question). Do the recursion. Contrast worked out in §7.
- **LC 235 (LCA in a BST)** — even simpler: walk down from the root while both values are on the
  same side. O(depth), no preprocessing.
- *"Distance between two nodes"* on a **general graph** — that is BFS/Dijkstra, not LCA. LCA
  distance works only because a tree has exactly one path between any two vertices.
- *"kth ancestor"* when the tree is a **path of length ≤ 100** — just walk. Lifting has a real
  constant factor.

## 3. Minimal template, derived from the invariant

**Invariant.** `up[k][v]` is the ancestor of `v` exactly `2^k` levels above it, or `-1` if that
overshoots the root. `depth[v]` is the number of edges from the root to `v`.

Derivation of each piece:

1. **`up[0] = parent`.** Base case, by definition.
2. **`up[k][v] = up[k-1][up[k-1][v]]`, with `-1` absorbing.** Composition of two jumps of
   `2^(k-1)` is a jump of `2^k`. If the intermediate is `-1` we are already past the root, so the
   result is `-1`.
3. **`LOG = n.bit_length()`.** The deepest possible ancestor distance is `n-1 < 2^LOG`.
4. **kth ancestor**: `k = Σ 2^b` over its set bits, and jumps compose, so apply `up[b]` for each
   set bit. Guard `k >= n` → `-1` up front, so `b` never exceeds `LOG-1`.
5. **LCA, phase 1**: equalise depths with `kth_ancestor(deeper, |depth difference|)`. After this
   the LCA is the same for the pair, because moving the deeper node up to the shallower node's
   depth never passes the LCA (the LCA is at depth ≤ min of the two).
6. **LCA, phase 2**: for `k` from high to low, jump both **iff** `up[k][u] != up[k][v]`. If they
   are equal, that ancestor is at or above the LCA — jumping would overshoot. If they differ,
   that ancestor is strictly *below* the LCA, so the jump is safe. When the loop ends, `u` and
   `v` are distinct children-of-the-LCA, so `up[0][u]` is the answer.
7. **`dist(u,v) = depth[u] + depth[v] − 2·depth[lca]`** — the two vertical legs.

```python
def build_children(parent, n):
    ch = [[] for _ in range(n)]
    root = -1
    for v in range(n):
        if parent[v] == -1:
            root = v
        else:
            ch[parent[v]].append(v)
    return ch, root


class LCA:
    def __init__(self, n, parent, root=0):
        self.n = n
        self.LOG = max(1, n.bit_length())                # rule 3
        ch, _ = build_children(parent, n)
        self.depth = [0]*n
        st = [root]
        while st:                                        # iterative: no recursion limit
            v = st.pop()
            for w in ch[v]:
                self.depth[w] = self.depth[v] + 1
                st.append(w)
        up = [[-1]*n for _ in range(self.LOG)]
        up[0] = list(parent)                             # rule 1
        for k in range(1, self.LOG):                     # rule 2
            prev, cur = up[k-1], up[k]
            for v in range(n):
                m = prev[v]
                cur[v] = -1 if m == -1 else prev[m]
        self.up = up

    def kth_ancestor(self, v, k):                        # rule 4
        if k >= self.n:
            return -1
        b = 0
        while k and v != -1:
            if k & 1:
                v = self.up[b][v]
            k >>= 1; b += 1
        return v

    def lca(self, u, v):
        if self.depth[u] < self.depth[v]:
            u, v = v, u
        u = self.kth_ancestor(u, self.depth[u] - self.depth[v])       # rule 5
        if u == v:
            return u
        for k in range(self.LOG - 1, -1, -1):                        # rule 6
            if self.up[k][u] != self.up[k][v]:
                u = self.up[k][u]; v = self.up[k][v]
        return self.up[0][u]

    def dist(self, u, v):                                            # rule 7
        a = self.lca(u, v)
        return self.depth[u] + self.depth[v] - 2*self.depth[a]


def naive_kth(parent, v, k):
    for _ in range(k):
        if v == -1:
            return -1
        v = parent[v]
    return v


def naive_lca(parent, u, v):
    anc = set(); x = u
    while x != -1:
        anc.add(x); x = parent[x]
    x = v
    while x != -1:
        if x in anc:
            return x
        x = parent[x]
    return -1


import random
random.seed(41)
for _ in range(300):
    n = random.randint(1, 30)
    parent = [-1] + [random.randrange(v) for v in range(1, n)]
    L = LCA(n, parent, 0)
    for u in range(n):
        for k in range(n + 2):
            assert L.kth_ancestor(u, k) == naive_kth(parent, u, k), (parent, u, k)
        for v in range(n):
            want = naive_lca(parent, u, v)
            assert L.lca(u, v) == want, (parent, u, v)
            d = 0; x = u
            while x != want: d += 1; x = parent[x]
            x = v
            while x != want: d += 1; x = parent[x]
            assert L.dist(u, v) == d
print("binary lifting (kth ancestor, LCA, distance) == naive walking, 300 trees, all pairs")
```

## 4. Worked example — LC 1483 *Kth Ancestor of a Tree Node*

**a. Problem.** A tree with `n` nodes numbered `0..n-1`, given by `parent[i]` (`parent[0] = -1`).
Implement `TreeAncestor(n, parent)` and `getKthAncestor(node, k)` returning the `k`-th ancestor
of `node`, or `-1` if it does not exist. Constraints: `1 <= k <= n <= 5·10^4`,
`0 <= parent[i] < n` for `i > 0`, and **at most 5·10^4 queries**.

**Thought process — what actually goes through your head, in order:**

1. *It is a class with a constructor and a query method, and there are up to 5·10⁴ queries.*
   That shape always means the same thing: **the constructor is allowed to be expensive; the
   query is not.** Before I think about trees at all, I know I am looking for a preprocessing/
   query split. Also `parent[]` is already the "one step up" function, so no tree building is
   needed.
2. *First idea: just walk up `k` times per query.* O(k) per query, O(n) worst case (a path).
   `5·10⁴ queries × 5·10⁴ steps = 2.5·10⁹`. **Killed by the constraints**, and by exactly the
   input the constraints permit: a bamboo tree with `k = n-1`.
3. *Second idea: precompute every answer — a table `anc[v][k]` for all `k`.* O(n²) = 2.5·10⁹
   entries. **Killed by memory**, not time. But it is a useful failure: it tells me the answer
   is a *compressed* version of that table, so the question becomes "what do I store instead of
   all `k`?"
4. *Third idea, and the one that works: store only `k` that are powers of two.* Because jumps
   compose — going up `a` then up `b` is going up `a+b` — any `k` decomposes into at most
   `log₂ n ≈ 16` power-of-two jumps. The table is `16 × 5·10⁴ = 8·10⁵` entries, and each row is
   built from the previous one in O(n): `up[k][v] = up[k-1][up[k-1][v]]`. The cue: **"answer many
   k-step queries" + "steps compose" → doubling.** The same cue fires for fast exponentiation,
   sparse tables, and the "where am I after k moves" functional-graph question.
5. *Last details before typing.* `-1` must absorb: once a jump falls off the root, everything
   above is `-1`. And `k` can exceed `n` in principle, so `k >= n → -1` guards the bit loop from
   indexing past `LOG`. I check that guard explicitly, because "it can't happen" is how the
   `IndexError` gets in.

**b. Brute force.** Walk up one parent at a time. **Time O(k) per query, O(q·n) total**;
**space O(1)** beyond the input. Correct, ~2.5·10⁹ steps at the limits.

**c. The key observation.** Ancestor jumps compose: `anc(anc(v, a), b) = anc(v, a+b)`. Therefore
storing the `log n` power-of-two jumps suffices to synthesise every `k` in `log n` steps, and
each stored level is computable from the previous by applying it twice.

**d. Derivation.** `up[0][v] = parent[v]`; `up[k][v] = up[k-1][up[k-1][v]]` with `-1` absorbing;
query by iterating the set bits of `k`. Build `O(n log n)`, query `O(log n)`.

**e. Dry run** on `n = 7`, `parent = [-1, 0, 0, 1, 1, 2, 2]` (a complete binary tree).

`up[0] = [-1, 0, 0, 1, 1, 2, 2]`
`up[1][v] = up[0][up[0][v]]`:

| v | `up[0][v]` | `up[1][v]` | `up[2][v]` |
|---|---|---|---|
| 0 | -1 | -1 | -1 |
| 1 | 0 | -1 | -1 |
| 2 | 0 | -1 | -1 |
| 3 | 1 | 0 | -1 |
| 4 | 1 | 0 | -1 |
| 5 | 2 | 0 | -1 |
| 6 | 2 | 0 | -1 |

`getKthAncestor(6, 3)`: `k = 3 = 11₂`. Bit 0 set → `v = up[0][6] = 2`, `k → 1`, `b → 1`. Bit 0
of 1 set → `v = up[1][2] = -1`. Answer **-1** ✓ (node 6 is at depth 2, so it has no 3rd
ancestor). Note the `-1` propagated correctly rather than indexing `up[1][-1]`.

`getKthAncestor(5, 2)`: `k = 2 = 10₂`. Bit 0 clear, `k → 1`, `b → 1`. Bit 0 of 1 set →
`v = up[1][5] = 0`. Answer **0** ✓.

**f. Code.**

```python
class TreeAncestor:
    """LC 1483. Build O(n log n), query O(log n)."""
    def __init__(self, n, parent):
        self.n = n
        LOG = max(1, n.bit_length())
        up = [list(parent)] + [[-1]*n for _ in range(LOG - 1)]
        for k in range(1, LOG):
            prev, cur = up[k-1], up[k]
            for v in range(n):
                m = prev[v]
                if m != -1:                      # -1 absorbs: past the root stays past the root
                    cur[v] = prev[m]
        self.up = up

    def getKthAncestor(self, node, k):
        if k >= self.n:                          # no n-node tree has an ancestor that far up
            return -1
        b = 0
        while k and node != -1:
            if k & 1:
                node = self.up[b][node]
            k >>= 1; b += 1
        return node


T = TreeAncestor(7, [-1, 0, 0, 1, 1, 2, 2])
assert T.getKthAncestor(3, 1) == 1
assert T.getKthAncestor(5, 2) == 0
assert T.getKthAncestor(6, 3) == -1

import random
random.seed(4)
for _ in range(300):
    n = random.randint(1, 60)
    parent = [-1] + [random.randrange(v) for v in range(1, n)]
    T = TreeAncestor(n, parent)
    for v in range(n):
        for k in range(0, n + 3):
            x = v
            for _ in range(k):
                if x == -1: break
                x = parent[x]
            assert T.getKthAncestor(v, k) == x, (parent, v, k)
# the shape that kills the naive walk: a bamboo of 50000 nodes
n = 50000
T = TreeAncestor(n, [-1] + list(range(n - 1)))
assert T.getKthAncestor(n - 1, n - 1) == 0
assert T.getKthAncestor(n - 1, n) == -1
assert T.getKthAncestor(12345, 1000) == 11345
print("LC 1483 == naive parent-walking on 300 random trees, plus a 50000-node bamboo")
```

**g. Complexity.** **Build: time Θ(n log n)** — `log n` rows, each filled with one array lookup
per vertex; **space Θ(n log n)** — that is `16 × 5·10⁴ = 8·10⁵` integers here, about 6 MB as a
Python list of lists, which fits. **Query: Θ(log n)** — at most one table lookup per bit of `k`,
and `k < n ≤ 2^LOG`.

## 5. Correctness / invariant proof

**Table.** By induction on `k`: `up[0][v]` is the parent (1 level up) by definition. If
`up[k-1][x]` is the ancestor `2^(k-1)` levels above `x` for all `x`, then
`up[k][v] = up[k-1][up[k-1][v]]` is `2^(k-1) + 2^(k-1) = 2^k` levels above `v`, and if either
step falls off the root the composite does too, which the `-1` absorption encodes. ∎

**kth ancestor.** Jumps compose, and `k = Σ_{b ∈ bits(k)} 2^b`. Applying `up[b]` for each set bit
in increasing order therefore lands exactly `k` levels up, or `-1` if the chain runs out. ∎

**LCA phase 1 is safe.** Let `a = lca(u,v)`. Then `depth[a] <= min(depth[u], depth[v])`. Lifting
the deeper vertex by `|depth[u] − depth[v]|` moves it to depth `min(...) >= depth[a]`, so it does
not pass `a`; and the vertex it lands on is still a descendant-or-equal of `a` (ancestors of `u`
above `a` are also ancestors of `v`). So the LCA is unchanged. ∎

**LCA phase 2 is exhaustive.** After phase 1, `depth[u] == depth[v]`. If `u == v` we are done.
Otherwise let `d` be the number of levels from `u` up to `a`; `d >= 1`. Claim: the loop moves `u`
and `v` up by exactly `d − 1` levels. Consider `k` from high to low. `up[k][u] != up[k][v]` iff
`2^k < d` (if `2^k >= d`, both land at or above `a`, and at equal depth, which forces equality;
if `2^k < d`, both are strictly below `a`, at equal depth, in different subtrees of `a`, hence
different). So the loop takes exactly the jumps forming the binary representation of `d − 1`
from the top down — this is the standard "greedily take the largest safe step" argument, and it
terminates with `u, v` being the two distinct children of `a` on the respective paths. Hence
`up[0][u] = a`. ∎

**Distance.** The unique `u–v` path in a tree goes up from `u` to `a` and down to `v`, of lengths
`depth[u] − depth[a]` and `depth[v] − depth[a]`. ∎

## 6. Common mistakes, with counterexamples

**M1 — `LOG` too small, or no guard on large `k`.**

```python
class TA:
    def __init__(self, n, parent, guard):
        self.n = n; self.guard = guard
        LOG = max(1, n.bit_length())
        up = [list(parent)] + [[-1]*n for _ in range(LOG - 1)]
        for k in range(1, LOG):
            for v in range(n):
                m = up[k-1][v]
                if m != -1: up[k][v] = up[k-1][m]
        self.up = up
    def get(self, node, k):
        if self.guard and k >= self.n:
            return -1
        b = 0
        while k and node != -1:
            if k & 1:
                node = self.up[b][node]
            k >>= 1; b += 1
        return node

ok = TA(3, [-1, 0, 1], guard=True)
assert ok.get(2, 5) == -1
bad = TA(3, [-1, 0, 1], guard=False)
try:
    bad.get(2, 5)
    print("no error (implementation-dependent)")
except IndexError as e:
    print("without the k >= n guard, getKthAncestor(2, 5) raises IndexError:", e)
```

`n = 3` gives `LOG = 2`, so rows `up[0]` and `up[1]` exist. A query with `k = 5 = 101₂` needs bit
2 and indexes `self.up[2]` → `IndexError`. LC 1483 promises `k <= n`, so this survives there and
then crashes the first time you reuse the class with an unconstrained `k`.

**M2 — `up[0][root] = 0` instead of `-1`** (using the root as its own parent). Then the root is
its own ancestor at every distance, and `getKthAncestor(root, 5)` returns `0` instead of `-1`.
Some implementations *want* that (it makes LCA branch-free); if you choose it, you must
special-case the "does it exist" question separately.

**M3 — jumping in the LCA loop when the ancestors are equal.**

```python
def build(n, parent):
    LOG = max(1, n.bit_length())
    up = [list(parent)] + [[-1]*n for _ in range(LOG-1)]
    for k in range(1, LOG):
        for v in range(n):
            m = up[k-1][v]
            up[k][v] = -1 if m == -1 else up[k-1][m]
    dep = [0]*n
    for v in range(1, n):
        d = 0; x = v
        while x != 0:
            x = parent[x]; d += 1
        dep[v] = d
    return up, dep, LOG

def kth(up, LOG, n, v, k):
    if k >= n: return -1
    b = 0
    while k and v != -1:
        if k & 1: v = up[b][v]
        k >>= 1; b += 1
    return v

def lca(n, parent, u, v, equal_test):
    up, dep, LOG = build(n, parent)
    if dep[u] < dep[v]: u, v = v, u
    u = kth(up, LOG, n, u, dep[u]-dep[v])
    if u == v: return u
    for k in range(LOG-1, -1, -1):
        cond = (up[k][u] == up[k][v]) if equal_test else (up[k][u] != up[k][v])
        if cond:                                   # equal_test=True is the BUG
            u = up[k][u]; v = up[k][v]
    return up[0][u]

def naive_lca(parent, u, v):
    anc = set(); x = u
    while x != -1: anc.add(x); x = parent[x]
    x = v
    while x != -1:
        if x in anc: return x
        x = parent[x]
    return -1

parent = [-1, 0, 0, 1, 1, 2, 2]                     # complete binary tree of 7 nodes
for a, b in ((3, 4), (5, 6), (3, 6)):
    print(f"lca({a},{b}) correct:", naive_lca(parent, a, b),
          " with != :", lca(7, parent, a, b, False),
          " with == :", lca(7, parent, a, b, True))
assert naive_lca(parent, 3, 4) == 1
assert lca(7, parent, 3, 4, False) == 1
assert lca(7, parent, 3, 4, True) == 2              # WRONG, and not even an error
assert lca(7, parent, 3, 6, True) == 2              # every query returns the same wrong node
```

Nodes 3 and 4 are siblings under 1. The correct loop declines every jump (their ancestors are
always equal at every level) and returns `up[0][3] = 1`. Inverting the test makes it jump when
equal, so `u` sails past the root to `-1` — and then `up[0][-1]` is **not** an error in Python,
it is `up[0][6] = 2`. The function returns **2**, a real node id, for `lca(3,4)`, for
`lca(3,6)`, and for most other pairs. A wrong answer that looks like an answer is much harder to
notice than a crash; this is one of several places in this file where Python's negative indexing
converts a bug into a plausible lie.

**M4 — recursive depth computation.** A bamboo of 5·10⁴ nodes. Use the iterative fill in §3.

**M5 — rebuilding the table per query.** It is a constructor's job. The `lca()` helper in M3
rebuilds it every call *on purpose*, to keep the demo self-contained — do not copy that shape.

## 7. Interview variations

### LC 236 versus lifting — when is the table worth it?

**LC 236** gives a binary tree as node objects and asks for **one** LCA. The answer is:

```python
class TreeNode:
    def __init__(self, val, left=None, right=None):
        self.val = val; self.left = left; self.right = right

def lowestCommonAncestor(root, p, q):
    """LC 236 — one query, O(n) time, O(h) stack. No preprocessing."""
    if root is None or root is p or root is q:
        return root
    L = lowestCommonAncestor(root.left, p, q)
    R = lowestCommonAncestor(root.right, p, q)
    if L and R:
        return root                # p and q are on opposite sides -> this node is the LCA
    return L or R                  # both on one side -> pass that side's answer up


n3 = TreeNode(3); n5 = TreeNode(5); n1 = TreeNode(1)
n6 = TreeNode(6); n2 = TreeNode(2); n0 = TreeNode(0); n8 = TreeNode(8)
n7 = TreeNode(7); n4 = TreeNode(4)
n3.left, n3.right = n5, n1
n5.left, n5.right = n6, n2
n2.left, n2.right = n7, n4
n1.left, n1.right = n0, n8
assert lowestCommonAncestor(n3, n5, n1) is n3
assert lowestCommonAncestor(n3, n5, n4) is n5
print("LC 236 recursive LCA ok — 6 lines, no table, right answer")
```

**The decision rule.** Let `q` be the number of queries.

| situation | use |
|---|---|
| `q = 1`, tree given as pointers | the 6-line recursion — O(n) total |
| `q` small (≤ ~20) and `n` large | the recursion per query, or root-and-walk-up |
| `q` comparable to `n` | binary lifting: O(n log n + q log n) beats O(q·n) |
| `q ≫ n` and O(1) queries matter | Euler tour + sparse table: O(n log n) build, **O(1)** query |
| the tree changes between queries | neither — link-cut trees / small-to-large, out of scope |

Crossover arithmetic: lifting pays off when `n log n + q log n < q · n`, i.e. roughly when
`q > log n`. With `n = 10^5` that is `q > 17`. So "many queries" starts far earlier than people
expect — but for exactly one query, building the table is strictly worse.

### Euler tour + sparse table — O(1) queries

Write down the vertices in DFS order, recording each vertex **every time** the DFS touches it
(on entry and after each child returns). That gives an array of `2n − 1` entries. Between the
first occurrence of `u` and the first occurrence of `v`, the entry of **minimum depth** is the
LCA — because the tour between them must climb to their common ancestor and no higher. So LCA
becomes range-minimum, which a sparse table answers in O(1).

```python
class LCAEuler:
    """Euler tour + sparse table: O(n log n) build, O(1) query."""
    def __init__(self, n, parent, root=0):
        ch = [[] for _ in range(n)]
        for v in range(n):
            if parent[v] != -1:
                ch[parent[v]].append(v)
        euler = []; first = [-1]*n; depth = [0]*n
        st = [(root, 0, 0)]
        while st:
            v, d, i = st[-1]
            if i == 0:
                first[v] = len(euler)
            if i < len(ch[v]):
                st[-1] = (v, d, i + 1)
                euler.append(v)                   # record v before descending
                w = ch[v][i]; depth[w] = d + 1
                st.append((w, d + 1, 0))
            else:
                euler.append(v)                   # record v on the way back up
                st.pop()
        self.euler, self.first, self.depth = euler, first, depth
        m = len(euler)
        K = max(1, m.bit_length())
        sp = [list(range(m))]                     # store ARGMIN indices, not values
        for k in range(1, K):
            half = 1 << (k - 1); prev = sp[-1]; row = []
            for i in range(m - (1 << k) + 1):
                a, b = prev[i], prev[i + half]
                row.append(a if depth[euler[a]] <= depth[euler[b]] else b)
            sp.append(row)
        self.sp = sp

    def lca(self, u, v):
        l, r = self.first[u], self.first[v]
        if l > r:
            l, r = r, l
        k = (r - l + 1).bit_length() - 1           # two overlapping windows of length 2^k
        a = self.sp[k][l]; b = self.sp[k][r - (1 << k) + 1]
        e, d = self.euler, self.depth
        return e[a] if d[e[a]] <= d[e[b]] else e[b]


def naive_lca(parent, u, v):
    anc = set(); x = u
    while x != -1: anc.add(x); x = parent[x]
    x = v
    while x != -1:
        if x in anc: return x
        x = parent[x]
    return -1

import random
random.seed(41)
for _ in range(300):
    n = random.randint(1, 30)
    parent = [-1] + [random.randrange(v) for v in range(1, n)]
    E = LCAEuler(n, parent, 0)
    for u in range(n):
        for v in range(n):
            assert E.lca(u, v) == naive_lca(parent, u, v), (parent, u, v)
print("Euler-tour + sparse-table LCA == naive walking, 300 random trees, all pairs")
```

Overlapping windows are legal because `min` is **idempotent** (`min(x,x) = x`), so covering
`[l,r]` with two possibly-overlapping ranges of length `2^k` is correct. Sum would not allow it.

### Carrying an aggregate up the table

`up[k][v]` can be paired with `mx[k][v]` = the maximum edge weight on the `2^k`-jump. The build
rule is `mx[k][v] = max(mx[k-1][v], mx[k-1][up[k-1][v]])`, and the query maxes over the same
jumps it takes. This is what Pattern 11 needs for second-best MST, and it answers "the heaviest
/ lightest edge on the path between `u` and `v`" in O(log n).

```python
class MaxEdgeLCA:
    """Maximum edge weight on the tree path u..v, in O(log n)."""
    def __init__(self, n, tree_adj, root=0):
        LOG = max(1, n.bit_length())
        par = [-1]*n; mx = [0]*n; depth = [0]*n
        seen = [False]*n; seen[root] = True; st = [root]
        while st:
            v = st.pop()
            for w, wt in tree_adj[v]:
                if not seen[w]:
                    seen[w] = True; par[w] = v; mx[w] = wt
                    depth[w] = depth[v] + 1; st.append(w)
        up  = [par] + [[-1]*n for _ in range(LOG - 1)]
        mxs = [mx]  + [[0]*n  for _ in range(LOG - 1)]
        for k in range(1, LOG):
            for v in range(n):
                m = up[k-1][v]
                if m != -1:
                    up[k][v] = up[k-1][m]
                    mxs[k][v] = max(mxs[k-1][v], mxs[k-1][m])
        self.up, self.mxs, self.depth, self.LOG = up, mxs, depth, LOG

    def max_on_path(self, u, v):
        best = 0
        if self.depth[u] < self.depth[v]:
            u, v = v, u
        d = self.depth[u] - self.depth[v]; k = 0
        while d:
            if d & 1:
                best = max(best, self.mxs[k][u]); u = self.up[k][u]
            d >>= 1; k += 1
        if u == v:
            return best
        for k in range(self.LOG - 1, -1, -1):
            if self.up[k][u] != self.up[k][v]:
                best = max(best, self.mxs[k][u], self.mxs[k][v])
                u = self.up[k][u]; v = self.up[k][v]
        return max(best, self.mxs[0][u], self.mxs[0][v])


from collections import deque
def brute_max_on_path(n, tree_adj, u, v):
    dq = deque([(u, 0, -1)])
    while dq:
        x, m, p = dq.popleft()
        if x == v:
            return m
        for y, w in tree_adj[x]:
            if y != p:
                dq.append((y, max(m, w), x))
    return None

import random
random.seed(43)
for _ in range(300):
    n = random.randint(1, 20)
    parent = [-1] + [random.randrange(v) for v in range(1, n)]
    tree_adj = [[] for _ in range(n)]
    for v in range(1, n):
        w = random.randint(1, 50)
        tree_adj[v].append((parent[v], w)); tree_adj[parent[v]].append((v, w))
    M = MaxEdgeLCA(n, tree_adj, 0)
    for u in range(n):
        for v in range(n):
            assert M.max_on_path(u, v) == brute_max_on_path(n, tree_adj, u, v), (parent, u, v)
print("max-edge-on-path via lifting == BFS brute force, 300 random weighted trees")
```

### Other twists

- **Binary lifting on a functional graph** (Pattern 5): `up[k][v] = up[k-1][up[k-1][v]]` needs no
  tree at all, only a function. "Where am I after `k` steps" in O(log k). (LC 2836.)
- **LCA with the tree given as edges and no root** — pick any root; LCA is root-dependent, so the
  problem must specify one, and if it does not, it probably wants *distance*, which is
  root-independent.
- **Offline LCA** — Tarjan's union-find LCA answers all `q` queries in O((n+q)·α) total, beating
  lifting, if you may read all queries first.
- **Kth node on the path from `u` to `v`** — compute `a = lca(u,v)`; if `k <= depth[u]-depth[a]`
  it is `kth_ancestor(u, k)`, else `kth_ancestor(v, dist(u,v) - k)`.

## 8. Practice problems — NO solutions

**Entry ticket**
- 235. Lowest Common Ancestor of a Binary Search Tree
- 236. Lowest Common Ancestor of a Binary Tree
- 1123. Lowest Common Ancestor of Deepest Leaves

**Core**
- 1483. Kth Ancestor of a Tree Node
- 2846. Minimum Edge Weight Equilibrium Queries in a Tree
- 1697. Checking Existence of Edge Length Limited Paths (the offline/DSU alternative — compare)

**Stretch**
- 2836. Maximize Value of Function in a Ball Passing Game (lifting on a functional graph)
- 2277. Closest Node to Path in Tree
- Codeforces 191C. Fools and Roads (LCA + difference on tree)
- SPOJ LCA, QTREE (path queries with heavy-light decomposition — the next step up)
---

# Pattern 8 — 0-1 BFS and Dijkstra over a state product

## 1. Intuition, no code

Two ideas that look unrelated and are the same idea: **the vertex of the search is not
necessarily the vertex of the graph, and the ordering structure should be the cheapest one that
still keeps the frontier sorted.**

### 0-1 BFS

Plain BFS is correct because, with unit weights, the queue is automatically sorted: every vertex
popped has distance `d`, and every vertex pushed has distance `d + 1`, so the queue holds at
most two distinct values and they are in order.

Now let edges cost **0 or 1**. Dijkstra works but pays `log V` per push for an ordering you can
maintain by hand: a 0-edge produces a neighbour at the *same* distance, a 1-edge one at
distance + 1. Use a **deque**: push same-distance neighbours at the **front**, next-distance
neighbours at the **back**. The deque still holds at most two distinct distance values in
non-decreasing order, so popping from the front still yields the minimum. Cost: Θ(V + E), no
heap, no log.

### Dijkstra over a state product

Dijkstra's correctness rests on one property: **every prefix of an optimal path is itself an
optimal path to its endpoint.** That is why settling a vertex at its minimum distance is safe —
nothing later can improve it.

Add a *budget* to the problem ("at most k stops", "at most k obstacles removed", "fuel capacity
c") and the property **dies**. The cheapest way to reach an intermediate vertex may spend so
much budget that it cannot be extended, while a costlier route with budget left over can. The
cheapest prefix is no longer part of the best whole.

The fix is not to abandon Dijkstra. It is to notice that Dijkstra was always correct **on the
state graph**, and that you had been using the wrong state. Make the state `(vertex, budget
used)`. On that graph, prefixes of optimal paths *are* optimal again, and Dijkstra is exactly
correct. The price is a factor `k` in the state count.

> **The one sentence to carry into an interview:** *Dijkstra is correct on the graph whose
> vertices are the states of the problem; if adding a constraint breaks it, the constraint
> belongs in the state.*

## 2. Recognition — how to spot it

**0-1 BFS** — when every edge weight is in `{0, 1}`, and the problem usually says so in words:

- "you may change the direction of an arrow at a cost of 1; following it is free" (LC 1368);
- "moving to an empty cell is free, removing an obstacle costs 1" (LC 2290);
- "flipping a bit costs 1, keeping it costs 0";
- **or** a "minimum number of X to change" question where doing nothing is always an option.

Generalisation: weights in `{0, w}` for a single fixed `w` (scale), and **Dial's algorithm** for
small integer weights `0..C` (a bucket queue of `C·V + 1` buckets).

**Dijkstra-with-state** — when the graph is weighted **and** something in the statement limits
how a path may be built:

- "at most `k` stops" (LC 787), "at most `k` eliminations" (LC 1293);
- "you have `c` fuel and can refuel at stations";
- "you may take at most one free edge";
- "alternate colours" (LC 1129 — state is `(node, colour of last edge)`);
- "collect keys" (LC 864 — state is `(cell, key bitmask)`).

**Looks applicable but is not:**

- *"Minimum cost path, positive weights, no side constraint"* — plain Dijkstra (file 20-22).
  Adding a state dimension for nothing multiplies your runtime.
- *"Minimum number of moves, all moves identical"* — plain BFS; 0-1 BFS with a deque is the same
  thing with extra code.
- *"Path with the minimum possible maximum edge"* — Dijkstra with `max` instead of `+` as the
  path operator (or binary search + flood fill). The state is still just the vertex; only the
  combining operator changes.
- *"Shortest path with **negative** edges"* — Bellman–Ford. A deque does not fix negativity;
  0-1 BFS specifically requires non-negative 0/1.

## 3. Minimal template, derived from the invariant

### 0-1 BFS

**Invariant.** At every moment the deque holds vertices whose tentative distances are
non-decreasing from front to back, and take at most two distinct values `d` and `d+1`.

1. Pop from the **front** → its distance is the minimum in the deque → it is settled.
2. Relaxing along a **0-edge** produces distance `d`, equal to the front's value, so it must go
   to the **front** to keep the order.
3. Relaxing along a **1-edge** produces `d + 1`, the larger of the two values, so it goes to the
   **back**.
4. No `visited` array is required — the `if new < dist[w]` test does the pruning, and a vertex
   may be pushed more than once but is only improved a bounded number of times.

```python
from collections import deque
import heapq, random


def zero_one_bfs(n, adj, src):
    """adj[v] = list of (w, cost) with cost in {0, 1}. Theta(V+E)."""
    INF = float('inf')
    dist = [INF] * n
    dist[src] = 0
    dq = deque([src])
    while dq:
        v = dq.popleft()                 # rule 1: front holds the minimum
        for w, c in adj[v]:
            nd = dist[v] + c
            if nd < dist[w]:
                dist[w] = nd
                if c == 0:
                    dq.appendleft(w)     # rule 2: same layer -> front
                else:
                    dq.append(w)         # rule 3: next layer -> back
    return dist


def dijkstra_ref(n, adj, src):
    INF = float('inf')
    dist = [INF] * n
    dist[src] = 0
    pq = [(0, src)]
    while pq:
        d, v = heapq.heappop(pq)
        if d > dist[v]:
            continue
        for w, c in adj[v]:
            if d + c < dist[w]:
                dist[w] = d + c
                heapq.heappush(pq, (dist[w], w))
    return dist


random.seed(51)
for _ in range(3000):
    n = random.randint(1, 9)
    adj = [[(v, random.randint(0, 1)) for v in range(n)
            if v != u and random.random() < 0.35] for u in range(n)]
    assert zero_one_bfs(n, adj, 0) == dijkstra_ref(n, adj, 0)
print("0-1 BFS == Dijkstra on 3000 random 0/1-weighted digraphs")
```

### Dijkstra over states

**Invariant.** Dijkstra settles states in non-decreasing cost order, and a settled state's cost
is final — *provided every prefix of an optimal path to a state is an optimal path to the prefix
state*. Choose the state so that this holds.

1. Enumerate what the problem constrains besides "which vertex am I at" — that is the extra
   dimension.
2. `dist` becomes a 2-D table `best[v][r]`.
3. The `visited`/dominance test must be **per state**, never per vertex. This is the line that
   people get wrong, and §6 shows the wrong output it produces.
4. Everything else is unchanged, because the state graph is just a graph.

## 4. Worked example — LC 1368 *Minimum Cost to Make at Least One Valid Path in a Grid*

**a. Problem.** An `m × n` grid where `grid[i][j]` is `1`, `2`, `3` or `4`, meaning the arrow in
that cell points right, left, down or up. Starting at `(0,0)` you follow arrows; you may change
the arrow of **any** cell to any direction at a cost of **1** per cell, each cell changed at
most once. Return the minimum cost to make a valid path from `(0,0)` to `(m-1, n-1)`.
Constraints: `1 <= m, n <= 100`, `1 <= grid[i][j] <= 4`.

**Thought process — what actually goes through your head, in order:**

1. *"Minimum cost", grid, moves in four directions.* The graph is obvious: cell → neighbour. The
   *interesting* part is the cost: moving in the arrow's direction is **free**, moving any other
   way costs **1**. So this is a weighted shortest path where the weights are only ever 0 or 1.
   I want to notice that fact explicitly, because "only 0 and 1" is a licence, not a detail.
2. *First idea: BFS.* Wrong for the obvious reason — BFS assumes uniform weights, and here two
   different moves out of the same cell have different costs. Concretely, on `[[1,2],[4,3]]`
   plain BFS would report 1 or 2 depending on scan order; the answer is 1 but BFS's reasoning
   for it is invalid, so it would be a lucky pass, not a solution. **Killed by the weights not
   being uniform.**
3. *Second idea: Dijkstra.* Correct. `m·n ≤ 10⁴` cells, 4 edges each — `O(4mn log(mn))` ≈
   `4·10⁴ · 14`, fine. I could stop here and I would pass. But there is a structural fact I have
   not used: **every weight is 0 or 1**, and Dijkstra's heap exists to order arbitrary reals.
4. *The observation that upgrades it:* with weights in `{0,1}`, the frontier can only ever hold
   two distinct distances, `d` and `d+1`. That is exactly the BFS situation with one extra
   layer. A deque maintains it: 0-cost neighbours at the front (same layer), 1-cost at the back
   (next layer). No heap, no log factor, and — more importantly under interview pressure —
   fewer moving parts to get wrong. The cue: **"every edge weight is 0 or 1" → deque.**
5. *One implementation trap I plan for before typing:* the arrow encoding. `1,2,3,4` maps to
   right, left, down, up. If I write `DIRS` in a different order from the encoding, everything
   still runs and the answers are quietly wrong. So I define `DIRS` so that index `k` corresponds
   to arrow value `k+1`, and I test on `[[1,1,3],[3,2,2],[1,1,4]]`, whose answer is 0 — a grid
   where the arrows already form a path is the sharpest test of the mapping.

**b. Brute force.** BFS/DFS over `(cell, cost)` with no pruning, or a Bellman–Ford-style
relaxation of the whole grid `m·n` times. **Time O((mn)²)** for the relaxation version;
**space O(mn)**. At 100×100 that is 10⁸ — too slow in Python, and needless.

**c. The key observation.** All edge weights lie in `{0, 1}`. So a monotone frontier can be
maintained with a deque instead of a heap: a 0-edge keeps you in the current distance layer, a
1-edge moves you to the next.

**d. Derivation.** Encode the four arrow values as directions `DIRS[k]` for arrow `k+1`. Edge
`(r,c) → (r+dr, c+dc)` has cost `0` if `grid[r][c] == k+1` else `1`. Run 0-1 BFS from `(0,0)`;
answer `dist[m-1][n-1]`.

**e. Dry run** on `grid = [[1,2],[4,3]]` (answer 1). `DIRS = [(0,1),(0,-1),(1,0),(-1,0)]`, so
arrow 1 = right, 2 = left, 3 = down, 4 = up.

| step | deque (front→back) | pop | relaxations | `dist` |
|---|---|---|---|---|
| 0 | `[(0,0)]` | — | — | `(0,0)=0`, rest ∞ |
| 1 | `[]` | `(0,0)` d=0 | arrow at (0,0) is 1 = right → `(0,1)` cost 0 → dist 0, **front**; down → `(1,0)` cost 1 → dist 1, back | `(0,1)=0`, `(1,0)=1` |
| 2 | `[(0,1), (1,0)]` | `(0,1)` d=0 | arrow is 2 = left → `(0,0)` cost 0, but `0 < 0` false; down → `(1,1)` cost 1 → dist 1, back | `(1,1)=1` |
| 3 | `[(1,0), (1,1)]` | `(1,0)` d=1 | arrow is 4 = up → `(0,0)` cost 0, no improvement; right → `(1,1)` cost 1 → 2, not < 1 | — |
| 4 | `[(1,1)]` | `(1,1)` d=1 | target already final | — |

Answer `dist[1][1] = 1` ✓. Note step 1: the free move went to the **front**, so `(0,1)` was
settled before `(1,0)` even though it was discovered at the same time — that is the ordering the
deque is buying.

**f. Code.**

```python
from collections import deque
import heapq, random


def minCost(grid):
    """LC 1368 — 0-1 BFS. DIRS[k] is the direction of arrow value k+1."""
    m, n = len(grid), len(grid[0])
    DIRS = [(0, 1), (0, -1), (1, 0), (-1, 0)]      # 1=right, 2=left, 3=down, 4=up
    INF = float('inf')
    dist = [[INF]*n for _ in range(m)]
    dist[0][0] = 0
    dq = deque([(0, 0)])
    while dq:
        r, c = dq.popleft()
        d = dist[r][c]
        for k, (dr, dc) in enumerate(DIRS):
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n:
                cost = 0 if grid[r][c] == k + 1 else 1
                if d + cost < dist[nr][nc]:
                    dist[nr][nc] = d + cost
                    (dq.appendleft if cost == 0 else dq.append)((nr, nc))
    return dist[m-1][n-1]


def minCost_dijkstra(grid):
    m, n = len(grid), len(grid[0])
    DIRS = [(0, 1), (0, -1), (1, 0), (-1, 0)]
    INF = float('inf')
    dist = [[INF]*n for _ in range(m)]
    dist[0][0] = 0
    pq = [(0, 0, 0)]
    while pq:
        d, r, c = heapq.heappop(pq)
        if d > dist[r][c]:
            continue
        for k, (dr, dc) in enumerate(DIRS):
            nr, nc = r + dr, c + dc
            if 0 <= nr < m and 0 <= nc < n:
                cost = 0 if grid[r][c] == k + 1 else 1
                if d + cost < dist[nr][nc]:
                    dist[nr][nc] = d + cost
                    heapq.heappush(pq, (dist[nr][nc], nr, nc))
    return dist[m-1][n-1]


assert minCost([[1,1,1,1],[2,2,2,2],[1,1,1,1],[2,2,2,2]]) == 3
assert minCost([[1,1,3],[3,2,2],[1,1,4]]) == 0        # arrows already form a path
assert minCost([[1,2],[4,3]]) == 1

random.seed(53)
for _ in range(2000):
    m, n = random.randint(1, 4), random.randint(1, 4)
    grid = [[random.randint(1, 4) for _ in range(n)] for _ in range(m)]
    assert minCost(grid) == minCost_dijkstra(grid), grid
print("LC 1368: 0-1 BFS == Dijkstra on the three samples and 2000 random grids")
```

**g. Complexity.** **Time Θ(m·n)** — each cell can be improved at most twice (its distance can
only take values `d` and `d+1` before it is settled; more precisely, each cell is pushed at most
once per strict improvement, and distances are bounded by `m+n`), and each pop does O(4) work;
in the standard analysis 0-1 BFS is Θ(V+E) = Θ(mn) because each *edge* causes at most one
push. **Space Θ(m·n)** — the `dist` grid plus a deque holding at most O(mn) entries.

## 5. Correctness / invariant proof

### 0-1 BFS

**Invariant.** Whenever the loop is about to pop, the deque's tentative distances are
non-decreasing from front to back, and `dist[back] − dist[front] <= 1`.

*Initially* the deque holds one element. *Preservation:* let `d = dist[front]`, the popped value.
Relaxing along a 0-edge yields `d`, which is pushed to the front and equals the previous front's
value, so non-decreasing order is preserved and the spread does not grow. Relaxing along a
1-edge yields `d + 1`; the back's value is `d` or `d + 1` by hypothesis, so appending `d + 1`
keeps the order and the spread at ≤ 1. ∎

**Correctness.** Because the deque is non-decreasing, the popped element always has the minimum
tentative distance in it — exactly Dijkstra's selection rule. Dijkstra's correctness argument
(non-negative weights ⇒ a settled minimum is final) applies verbatim. ∎

**Cost.** Each edge triggers at most one push (it only pushes on a strict improvement of the
head, and distances are integers bounded by `V`); each pop is O(1). Θ(V+E). ∎

*Where it breaks:* weights `{0, 2}`. The spread can then be 2, so the front is no longer the
minimum. (Scale to `{0,1}` first, or use Dial's buckets.)

### Dijkstra over states

Dijkstra needs: (i) non-negative weights, and (ii) **optimal substructure** — an optimal path to
`x` is composed of an optimal path to `x`'s predecessor. In the state graph
`S = V × {0..k}` with edges `(v, r) → (w, r+1)` of weight `c(v,w)`, both hold: weights are
unchanged, and an optimal path to `(w, r+1)` must arrive from some `(v, r)` by an optimal path
to `(v, r)` (otherwise substitute and improve). So Dijkstra on `S` is correct. ∎

The failure in the *unaugmented* graph is precisely the failure of (ii): "cheapest path to `v`"
is not a well-defined subproblem when a budget is also consumed, because two paths to `v` are
incomparable (one cheaper, one with more budget left). §6 exhibits it.

## 6. Common mistakes, with counterexamples

**M1 — plain Dijkstra with a per-vertex `visited` set on a budgeted problem (LC 787).** This is
the important negative result of this pattern.

*The problem:* `n` cities, `flights[i] = [from, to, price]`, and you may use at most `k`
**stops** (so at most `k + 1` edges). Find the cheapest price from `src` to `dst`, or `-1`.

*Why plain Dijkstra fails, derived:* Dijkstra settles a vertex at its minimum cost and never
looks at it again. That is valid only if the cheapest way to reach `v` is also *the most useful*
way to reach `v`. With an edge budget it is not: reaching `v` cheaply may have consumed more
edges, leaving too few to finish. The two quantities — cost so far and edges so far — are
**incomparable**, so "settled" is not well defined per vertex.

```python
import heapq, random


def cheapest_wrong(n, flights, src, dst, k):
    """Plain Dijkstra with a per-NODE settled set. WRONG under an edge budget."""
    g = [[] for _ in range(n)]
    for a, b, p in flights:
        g[a].append((b, p))
    pq = [(0, src, 0)]                     # (cost, node, edges used)
    done = [False]*n
    while pq:
        cost, v, e = heapq.heappop(pq)
        if v == dst:
            return cost
        if done[v]:                        # <-- the bug: settled per NODE, not per (node, edges)
            continue
        done[v] = True
        if e == k + 1:
            continue
        for w, p in g[v]:
            heapq.heappush(pq, (cost + p, w, e + 1))
    return -1


def cheapest_bellman(n, flights, src, dst, k):
    """k+1 rounds of relaxation; the snapshot enforces 'one more edge per round'."""
    INF = float('inf')
    dist = [INF]*n
    dist[src] = 0
    for _ in range(k + 1):
        nxt = dist[:]                                  # snapshot: read last round, write this
        for a, b, p in flights:
            if dist[a] + p < nxt[b]:
                nxt[b] = dist[a] + p
        dist = nxt
    return -1 if dist[dst] == INF else dist[dst]


def cheapest_state_dijkstra(n, flights, src, dst, k):
    """Dijkstra over states (node, edges-used): optimal substructure is restored."""
    g = [[] for _ in range(n)]
    for a, b, p in flights:
        g[a].append((b, p))
    INF = float('inf')
    best = [[INF]*(k + 2) for _ in range(n)]
    best[src][0] = 0
    pq = [(0, src, 0)]
    while pq:
        cost, v, e = heapq.heappop(pq)
        if v == dst:
            return cost
        if cost > best[v][e] or e == k + 1:
            continue
        for w, p in g[v]:
            if cost + p < best[w][e + 1]:
                best[w][e + 1] = cost + p
                heapq.heappush(pq, (cost + p, w, e + 1))
    return -1


def cheapest_brute(n, flights, src, dst, k):
    g = [[] for _ in range(n)]
    for a, b, p in flights:
        g[a].append((b, p))
    best = float('inf')
    st = [(src, 0, 0)]
    while st:
        v, c, e = st.pop()
        if v == dst:
            best = min(best, c); continue
        if e == k + 1:
            continue
        for w, p in g[v]:
            st.append((w, c + p, e + 1))
    return -1 if best == float('inf') else best


CE = [[0, 1, 1], [1, 2, 1], [0, 2, 5], [2, 3, 1], [0, 3, 100]]
print("flights", CE, " src=0 dst=3 k=1  (so at most 2 edges)")
print("  plain Dijkstra, settled per node :", cheapest_wrong(4, CE, 0, 3, 1))
print("  Bellman-Ford, k+1 rounds         :", cheapest_bellman(4, CE, 0, 3, 1))
print("  Dijkstra over (node, edges)      :", cheapest_state_dijkstra(4, CE, 0, 3, 1))
print("  brute force over all short walks :", cheapest_brute(4, CE, 0, 3, 1))
assert cheapest_wrong(4, CE, 0, 3, 1) == 100        # WRONG
assert cheapest_bellman(4, CE, 0, 3, 1) == 6
assert cheapest_state_dijkstra(4, CE, 0, 3, 1) == 6
assert cheapest_brute(4, CE, 0, 3, 1) == 6

assert cheapest_bellman(4, [[0,1,100],[1,2,100],[2,0,100],[1,3,600],[2,3,200]], 0, 3, 1) == 700
assert cheapest_bellman(3, [[0,1,100],[1,2,100],[0,2,500]], 0, 2, 1) == 200
assert cheapest_bellman(3, [[0,1,100],[1,2,100],[0,2,500]], 0, 2, 0) == 500

random.seed(57)
bad = 0
TRIALS = 6000
for _ in range(TRIALS):
    n = random.randint(3, 7)
    flights = []; seen = set()
    for _ in range(random.randint(3, 14)):
        a, b = random.randrange(n), random.randrange(n)
        if a != b and (a, b) not in seen:
            seen.add((a, b)); flights.append([a, b, random.randint(1, 20)])
    src, dst, k = 0, n - 1, random.randint(0, 2)
    want = cheapest_brute(n, flights, src, dst, k)
    assert cheapest_bellman(n, flights, src, dst, k) == want, (n, flights, k)
    assert cheapest_state_dijkstra(n, flights, src, dst, k) == want, (n, flights, k)
    if cheapest_wrong(n, flights, src, dst, k) != want:
        bad += 1
print(f"both correct methods match brute force on {TRIALS} random instances;")
print(f"the per-node-settled Dijkstra was wrong on {bad} of them ({100*bad/TRIALS:.2f}%)")
assert bad > 0
```

**Walk through the counterexample by hand.** `flights = [[0,1,1],[1,2,1],[0,2,5],[2,3,1],[0,3,100]]`,
`src = 0`, `dst = 3`, `k = 1` (at most 2 edges).

| pop | cost | node | edges | what the buggy version does |
|---|---|---|---|---|
| 1 | 0 | 0 | 0 | settle 0; push `(1,1,1)`, `(5,2,1)`, `(100,3,1)` |
| 2 | 1 | 1 | 1 | settle 1; push `(2,2,2)` |
| 3 | 2 | 2 | 2 | **settle 2** at cost 2 — but it took 2 edges, so it cannot be extended |
| 4 | 5 | 2 | 1 | node 2 is already settled → **discarded**, and this was the useful one |
| 5 | 100 | 3 | 1 | `v == dst` → return **100** |

Correct answer **6** (`0 → 2` for 5, then `2 → 3` for 1: two edges). The route `0→2` at cost 5
with only one edge used is strictly worse in cost and strictly better in budget, and Dijkstra's
per-node settle throws it away. The randomised sweep shows the bug fires on ~0.1% of random
instances — **rare enough to pass a careless test suite**, which is exactly why you must be able
to reason about it rather than test for it.

**M2 — pushing to the wrong end of the deque.** Swap `appendleft` and `append` in `zero_one_bfs`
and the deque is a stack-ish structure with no ordering guarantee; results are wrong whenever a
0-edge and a 1-edge compete. The randomised comparison against Dijkstra in §3 catches it
immediately, which is why that comparison lives in the template block.

**M3 — adding a `visited` set to 0-1 BFS.** A vertex may legitimately be improved after being
popped is *false* for correct 0-1 BFS — but a naive `visited` that blocks *pushes* rather than
relying on `dist` comparison can drop improvements. Use the `if nd < dist[w]` test; it is both
the pruning and the correctness condition.

**M4 — forgetting that "k stops" means "k+1 edges".** LC 787 counts intermediate stops. Off by
one here changes the answer on every instance where the budget binds.

**M5 — using the state product when the extra dimension is monotone and unnecessary.** If more
budget is never worse, keep only `bestBudget[v]` (the maximum remaining budget seen at `v`) and
prune when a new arrival has no more budget than that. This is LC 1293's optimisation and turns
`O(R·C·k)` into `O(R·C)` when `k` is large.

## 7. Interview variations

- **LC 2290 Minimum Obstacle Removal to Reach Corner** — literally 0-1 BFS: empty cell 0,
  obstacle 1.
- **LC 1293 Shortest Path in a Grid with Obstacles Elimination** — BFS over `(r, c, k_left)`;
  the "budget in the state" pattern with unit weights, so a plain queue suffices.
- **LC 864 Shortest Path to Get All Keys** — state `(r, c, keymask)`; unit weights, plain BFS.
- **LC 1129 Shortest Path with Alternating Colors** — state `(node, colour of the edge used to
  arrive)`; two copies of the graph.
- **LC 1928 Minimum Cost to Reach Destination in Time** — state `(node, time used)`; Dijkstra on
  cost, budget on time. The two-objective shape is the same as LC 787.
- **Dial's algorithm** — weights in `0..C`: keep `C·V + 1` buckets and sweep. O(V·C + E),
  beating Dijkstra when `C` is tiny and `V` is large.
- **Bidirectional Dijkstra / A\*** — when the target is a single known vertex and the state space
  is huge; A\* needs an admissible heuristic (Manhattan distance on a grid).
- **Why not Bellman–Ford everywhere?** Because `O(V·E)` is `10^{10}` at LeetCode's usual limits.
  Its niche is exactly two things: negative weights, and "at most k edges" (where the round
  count *is* the budget, as `cheapest_bellman` shows — a two-line solution to LC 787 that many
  people never notice).

## 8. Practice problems — NO solutions

**Entry ticket**
- 1091. Shortest Path in Binary Matrix
- 743. Network Delay Time
- 1514. Path with Maximum Probability

**Core**
- 1368. Minimum Cost to Make at Least One Valid Path in a Grid
- 787. Cheapest Flights Within K Stops
- 2290. Minimum Obstacle Removal to Reach Corner
- 1293. Shortest Path in a Grid with Obstacles Elimination
- 864. Shortest Path to Get All Keys

**Stretch**
- 1928. Minimum Cost to Reach Destination in Time
- 2093. Minimum Cost to Reach City With Discounts
- 1976. Number of Ways to Arrive at Destination
- 2577. Minimum Time to Visit a Cell In a Grid

---

# Pattern 9 — Max flow, min cut, and bipartite matching

## 1. Intuition, no code

### Flow

A **flow network** is a directed graph with a capacity on each edge, a source `s` and a sink `t`.
A **flow** pushes units from `s` to `t` obeying two rules: no edge exceeds its capacity, and
every vertex except `s` and `t` has inflow = outflow. **Max flow** is the largest total that can
be pushed.

**Ford–Fulkerson** is the whole idea in one sentence: *while there is a path from `s` to `t` with
spare capacity, push as much as it allows, and repeat.* The one non-obvious ingredient is the
**residual graph**: when you push `f` units along `u → v`, you not only reduce that edge's spare
capacity by `f`, you also add capacity `f` on the reverse edge `v → u`. That reverse edge is not
a real pipe; it is an *undo* — a later augmenting path may use it to say "route some of what I
sent through `u→v` somewhere else instead". Without the undo, a greedy first choice can wedge
the algorithm below the optimum. With it, "no augmenting path exists" provably means "maximum".

**Edmonds–Karp** = Ford–Fulkerson where the augmenting path is always the one with the **fewest
edges** (a BFS). That choice buys a bound that does not mention capacities at all: `O(V·E)`
augmentations, so `O(V·E²)` total.

**Dinic** improves it with two ideas layered on top:

1. **Level graph.** BFS from `s` to label every vertex with its distance; then only follow edges
   that go from level `L` to level `L+1`. All shortest augmenting paths live in this sub-graph.
2. **Blocking flow.** Instead of one path per BFS, saturate *all* shortest paths in the level
   graph before rebuilding it. The level of `t` strictly increases each phase, so there are at
   most `V` phases; each blocking flow costs `O(V·E)` with the **current-arc** trick (a per-vertex
   pointer that never rewinds — the same amortisation as Hierholzer). Total `O(V²·E)`, and
   `O(E·√V)` when all capacities are 1.

### Min cut, and why it is the same number

An **s–t cut** is a partition of the vertices into `S ∋ s` and `T ∋ t`; its capacity is the sum
of capacities of edges from `S` to `T`.

> **Max-flow min-cut theorem.** max flow = min cut.

`≤` is easy: every unit of flow must cross every cut, so any flow is bounded by any cut's
capacity. `≥` is the content: when no augmenting path remains, let `S` = vertices reachable
from `s` in the residual graph. Then every `S → T` edge is saturated and every `T → S` edge is
empty, so that cut's capacity **equals** the flow. Hence they meet.

This is why max flow is such a good hammer: **it computes a minimum "you must break/pay/remove
one of these" set**, which is how a huge number of problems are really phrased.

### Matching, and König

A **matching** in a bipartite graph is a set of edges no two of which share a vertex. Maximum
matching = max flow on the network `s → L` (cap 1), `L → R` (cap 1), `R → t` (cap 1). Unit
capacities give Dinic its `O(E√V)` bound — that is **Hopcroft–Karp**, which is exactly Dinic
specialised to this network.

> **König's theorem.** In a bipartite graph, **max matching = min vertex cover**.

And by complementation, **max independent set = n − max matching**.

That theorem is the disguise-remover. Whenever a problem says *"the minimum number of X such
that every Y touches one"* and the structure is bipartite, it is a min vertex cover, which is
NP-hard in general and **polynomial here** — via matching.

## 2. Recognition — how to spot it

Flow/matching is the answer when you see:

- "**maximum number of pairs**", "assign each worker to at most one job", "seat/schedule without
  conflicts" → bipartite matching;
- "**minimum number of X to remove/select so that every Y is covered/broken**" → min vertex cover
  (bipartite ⇒ König) or min cut;
- "**minimum cost to separate** these from those", "make it impossible to get from A to B" → min
  cut;
- "each resource has a capacity of `c`" → flow with capacities > 1;
- "**maximum independent set** in a bipartite graph" → `n − matching`;
- a small `n` with a 2-D conflict grid where the conflicts always cross a parity boundary
  (LC 1349).

**The two-second bipartiteness check** is often the crux: if every conflict changes some parity
(column parity, `(r+c)%2`, odd/even), the conflict graph is bipartite and König is legal.

**Looks applicable but is not:**

- *Maximum matching in a **general** graph* — Blossom (Edmonds). Not an interview answer; say
  the name and move on.
- *Minimum vertex cover in a **general** graph* — NP-hard. König is a bipartite-only miracle.
- *Weighted assignment ("minimise total cost of the perfect matching")* — Hungarian algorithm or
  min-cost max-flow, not plain matching. LC 1947 and LC 1595 are small enough for bitmask DP.
- *"Global min cut, no source/sink"* — Stoer–Wagner.
- *Small `n` where bitmask DP is simpler* — LC 1349 has `cols ≤ 8`, so `O(rows·4^cols)` DP is a
  perfectly good answer; know both and pick by constraint (§4).

## 3. Minimal template, derived from the invariant

**Invariant (flow):** at all times `cap[]` holds *residual* capacities, and for every edge `i`,
`cap[i] + cap[i^1]` is constant (the original forward capacity plus whatever was pushed back).
Pushing `f` on edge `i` means `cap[i] -= f; cap[i^1] += f`.

Design decisions that follow:

1. **Store edges in one flat array, pairing `i` with `i^1`.** Adding an edge appends the forward
   edge then the backward edge, so the reverse of `i` is `i ^ 1`. This makes the undo O(1) and
   is why every serious flow implementation looks like this.
2. **`g[v]` holds edge *indices*, not endpoints.** You need the index to reach `cap[i]`.
3. **Level BFS** over residual edges (`cap[i] > 0`).
4. **Blocking-flow DFS** restricted to `level[w] == level[v] + 1`, with `it[v]` never rewinding.
5. **Dead ends get `level[v] = -1`** so the phase never enters `v` again — this is what makes
   the blocking flow `O(V·E)` instead of exponential.

```python
from collections import deque
from itertools import combinations
import random


class Dinic:
    """Max flow. Edge i's reverse is edge i^1, which is what makes 'undo' O(1)."""
    def __init__(self, n):
        self.n = n
        self.g = [[] for _ in range(n)]        # rule 2: indices of edges leaving v
        self.to = []
        self.cap = []

    def add_edge(self, u, v, c):
        self.g[u].append(len(self.to)); self.to.append(v); self.cap.append(c)
        self.g[v].append(len(self.to)); self.to.append(u); self.cap.append(0)   # rule 1

    def _bfs(self, s, t):                      # rule 3
        self.level = [-1]*self.n
        self.level[s] = 0
        q = deque([s])
        while q:
            v = q.popleft()
            for e in self.g[v]:
                if self.cap[e] > 0 and self.level[self.to[e]] < 0:
                    self.level[self.to[e]] = self.level[v] + 1
                    q.append(self.to[e])
        return self.level[t] >= 0

    def _dfs(self, s, t):                      # rules 4 and 5, iteratively
        total = 0
        while True:
            stack = [s]; path = []
            while stack:
                v = stack[-1]
                if v == t:
                    f = min(self.cap[e] for e in path)
                    for e in path:
                        self.cap[e] -= f
                        self.cap[e ^ 1] += f
                    total += f
                    cut = next(i for i, e in enumerate(path) if self.cap[e] == 0)
                    del stack[cut+1:]; del path[cut:]     # retreat to the first saturated edge
                    continue
                advanced = False
                while self.it[v] < len(self.g[v]):
                    e = self.g[v][self.it[v]]
                    w = self.to[e]
                    if self.cap[e] > 0 and self.level[w] == self.level[v] + 1:
                        stack.append(w); path.append(e)
                        advanced = True
                        break
                    self.it[v] += 1            # rule 4: never rewinds
                if not advanced:
                    self.level[v] = -1         # rule 5: dead end, never enter v again this phase
                    stack.pop()
                    if path:
                        path.pop()
                    if not stack:
                        return total

    def max_flow(self, s, t):
        flow = 0
        while self._bfs(s, t):
            self.it = [0]*self.n
            flow += self._dfs(s, t)
        return flow

    def min_cut_side(self, s):
        """After max_flow: the vertices reachable from s in the residual graph = the S side."""
        seen = [False]*self.n
        seen[s] = True
        st = [s]
        while st:
            v = st.pop()
            for e in self.g[v]:
                if self.cap[e] > 0 and not seen[self.to[e]]:
                    seen[self.to[e]] = True; st.append(self.to[e])
        return seen


def brute_min_cut(n, edges, s, t):
    """Every s-t bipartition; the cut capacity is the sum of S->T original capacities."""
    best = None
    others = [v for v in range(n) if v != s and v != t]
    for r in range(len(others) + 1):
        for sub in combinations(others, r):
            S = set(sub) | {s}
            cap = sum(c for (u, v, c) in edges if u in S and v not in S)
            best = cap if best is None else min(best, cap)
    return best


random.seed(61)
for _ in range(600):
    n = random.randint(2, 7)
    edges = []; seen = set()
    for _ in range(random.randint(1, 14)):
        u, v = random.randrange(n), random.randrange(n)
        if u != v and (u, v) not in seen:
            seen.add((u, v)); edges.append((u, v, random.randint(0, 9)))
    s, t = 0, n - 1
    D = Dinic(n)
    for u, v, c in edges:
        D.add_edge(u, v, c)
    f = D.max_flow(s, t)
    assert f == brute_min_cut(n, edges, s, t), (n, edges)
    side = D.min_cut_side(s)                                  # and the cut it certifies
    assert sum(c for (u, v, c) in edges if side[u] and not side[v]) == f, (n, edges)
print("Dinic max flow == brute-force min cut on 600 random networks,")
print("and the residual-reachable set attains that minimum")
```

## 4. Worked example — LC 1349 *Maximum Students Taking Exam*

**a. Problem.** An `m × n` classroom; `seats[i][j]` is `'#'` (broken) or `'.'` (usable). A
student can see the answers of the students immediately to their **left**, **right**,
**upper-left** and **upper-right**. Place the maximum number of students so that no student can
see another's answers. Constraints: `1 <= m <= 8`, `1 <= n <= 8`.

**Thought process — what actually goes through your head, in order:**

1. *`m, n <= 8`. That is a screaming constraint.* 8 columns means a row's occupancy fits in a
   byte, so `2^8 = 256` masks per row, and `8 · 256 · 256 = 524288` — trivial. Before I have any
   idea, the constraint has already told me a bitmask DP over rows will fit. I write that down
   as the fallback and *then* think about whether there is something better to say.
2. *What is the conflict structure?* Left/right conflicts are within a row; upper-left and
   upper-right conflicts are between consecutive rows. Crucially there is **no vertical
   conflict** — a student directly behind another is fine. So the DP state is "the mask of the
   previous row", and the transition tests `s & (s<<1) == 0` (no two adjacent in this row) plus
   `(s<<1) & prev == 0` and `(s>>1) & prev == 0`.
3. *First idea rejected: greedy.* "Fill every other seat" fails as soon as broken seats break
   the pattern; on `[[".","#"],["#","."],["#","."],["#","."]]` a naive alternating fill gets 2
   or 4 depending on the rule, and the answer is 3. **Killed by a concrete input** — and it is a
   good one to remember, because it also kills the "answer = ceil(available/2)" guess.
4. *Now the interesting observation.* Look at the four conflict directions: `(0,±1)` and
   `(-1,±1)`. **Every one of them changes the column by exactly ±1**, hence changes the column's
   **parity**. So the conflict graph — vertices = usable seats, edges = "these two conflict" — is
   **bipartite**, with parts "even columns" and "odd columns". That is not a coincidence to
   admire; it is a licence. In a bipartite graph, maximum independent set is computable, and it
   equals `#vertices − max matching` by König.
5. *Which do I actually write?* Bitmask DP: ~15 lines, no theory, exactly fits `n ≤ 8`. Matching:
   ~30 lines, but it scales to `n = 50` and it is the answer to the natural follow-up ("what if
   the classroom were 50 columns wide?"). In an interview I write the DP and *say* the König
   argument — that combination is worth more than either alone. Here I write both and check they
   agree, which is also how I would validate the DP if I were unsure of it.
6. *The trap I nearly walked into with the matching model:* I first wrote the conflict edges as
   `(0,-1), (0,1), (-1,-1), (-1,1)` — copying the problem statement's four directions. That is
   wrong, because "A sees B" and "B sees A" are the same edge but the statement only lists them
   from the *looker's* point of view. A seat at `(r,c)` also conflicts with `(r+1, c±1)` (that
   student's upper-left/upper-right is me). Getting this wrong gave 4 instead of 3 on sample 2 —
   the same sample that killed the greedy. **Symmetrise the relation before building the graph.**

**b. Brute force.** Enumerate all subsets of usable seats and check pairwise conflicts.
**Time O(2^(mn) · mn)** — at 8×8 that is `2^64`, hopeless; even a per-row backtracking without
memoisation is `O(2^n·m)` paths in the worst case. **Space O(mn)**.

**c. The key observation (two of them, either one solves it).**
(i) There is no vertical conflict, so a row's feasibility depends only on the *previous* row's
mask → DP over `(row, mask)`.
(ii) Every conflict changes column parity, so the conflict graph is bipartite → maximum
independent set = `available − max matching` (König).

**d. Derivation.**
*Bitmask DP:* `dp[r][s] = max over prev of dp[r-1][prev] + popcount(s)` subject to `s ⊆ avail[r]`,
`s & (s<<1) == 0`, `(s<<1) & prev == 0`, `(s>>1) & prev == 0`. Enumerate submasks of `avail[r]`
with the `s = (s-1) & mask` trick.
*Matching:* build the bipartite conflict graph (even columns | odd columns) with the
**symmetrised** six offsets `(0,±1), (-1,±1), (+1,±1)`; run Kuhn; answer `available − matching`.

**e. Dry run** on `seats = [[".","#"],["#","."],["#","."],["#","."]]` (answer 3).

Usable seats: `(0,0)`, `(1,1)`, `(2,1)`, `(3,1)`. Conflicts: only `(0,0)`–`(1,1)` (that student's
upper-left is `(0,0)`). Vertical pairs like `(1,1)`–`(2,1)` are **not** conflicts.

*Via matching:* left part (even columns) `= {(0,0)}`, right part (odd columns)
`= {(1,1),(2,1),(3,1)}`; one edge. Max matching = 1. Answer `4 − 1 = 3` ✓.

*Via DP:*

| row | avail | legal `s` | best `dp` |
|---|---|---|---|
| 0 | `01₂` = 1 | `{0, 1}` | `dp[0]=0`, `dp[1]=1` |
| 1 | `10₂` = 2 | `{0, 2}` | from `prev=1`: `s=2` needs `(2<<1)&1==0` ✓ and `(2>>1)&1 = 1` ✗ → blocked. From `prev=0`: `s=2` → 1. So `dp[2] = max(1 (prev=1,s=0), 1 (prev=0,s=2)) = 1` |
| 2 | 2 | `{0, 2}` | `dp[2] = 1 + 1 = 2` (previous row's mask 2 does not conflict vertically) |
| 3 | 2 | `{0, 2}` | `dp[2] = 2 + 1 = 3` |

Answer **3** ✓. Row 1 is where the two models agree on the one real conflict.

**f. Code.**

```python
def maxStudents_bitmask(seats):
    """LC 1349 via DP over (row, occupancy mask). O(m * 4^n) worst case."""
    m, n = len(seats), len(seats[0])
    avail = [int(''.join('1' if c == '.' else '0' for c in reversed(row)), 2) for row in seats]
    prev = {0: 0}
    for r in range(m):
        cur = {}
        mask = avail[r]
        subsets = []
        s = mask
        while True:                                   # enumerate submasks of `mask`
            if not (s & (s << 1)):                    # no two adjacent within the row
                subsets.append(s)
            if s == 0:
                break
            s = (s - 1) & mask
        for s in subsets:
            best = -1
            for p, val in prev.items():
                if (s << 1) & p or (s >> 1) & p:      # upper-left / upper-right conflicts
                    continue
                best = max(best, val)
            if best >= 0:
                cur[s] = best + bin(s).count('1')
        prev = cur
    return max(prev.values())


def kuhn_matching(nl, nr, adj):
    """Maximum bipartite matching by augmenting paths. O(V*E)."""
    matchR = [-1]*nr
    def try_aug(u, seen):
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                if matchR[v] == -1 or try_aug(matchR[v], seen):
                    matchR[v] = u
                    return True
        return False
    res = 0
    for u in range(nl):
        if try_aug(u, [False]*nr):
            res += 1
    return res, matchR


def maxStudents_matching(seats):
    """LC 1349 via Konig: conflicts always change column parity, so the conflict graph is
    bipartite, and max independent set = #available - max matching."""
    m, n = len(seats), len(seats[0])
    left, right = [], []
    for r in range(m):
        for c in range(n):
            if seats[r][c] == '.':
                (left if c % 2 == 0 else right).append((r, c))
    li = {p: i for i, p in enumerate(left)}
    ri = {p: i for i, p in enumerate(right)}
    adj = [[] for _ in left]
    for (r, c) in left:
        # SYMMETRISED conflicts: my left/right, my upper diagonals, and my lower diagonals
        # (a student below-left of me sees me as their upper-right)
        for dr, dc in ((0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
            q = (r + dr, c + dc)
            if q in ri:
                adj[li[(r, c)]].append(ri[q])
    mm, _ = kuhn_matching(len(left), len(right), adj)
    return len(left) + len(right) - mm


s1 = [["#",".","#","#",".","#"],
      [".","#","#","#","#","."],
      ["#",".","#","#",".","#"]]
s2 = [[".","#"],["#","."],["#","."],["#","."]]
s3 = [["#",".",".",".","#"],
      [".","#",".","#","."],
      [".",".","#",".","."],
      [".","#",".","#","."],
      ["#",".",".",".","#"]]
for s, want in ((s1, 4), (s2, 3), (s3, 10)):
    assert maxStudents_bitmask(s) == want, (s, maxStudents_bitmask(s))
    assert maxStudents_matching(s) == want, (s, maxStudents_matching(s))

import random
random.seed(67)
for _ in range(600):
    m, n = random.randint(1, 5), random.randint(1, 6)
    g = [[random.choice('.#') for _ in range(n)] for _ in range(m)]
    a, b = maxStudents_bitmask(g), maxStudents_matching(g)
    assert a == b, (g, a, b)
print("LC 1349: bitmask DP == Konig/matching on the 3 samples and 600 random classrooms")
```

**g. Complexity.**
*Bitmask DP:* **Time O(m · 3^n)** in the tight analysis — for each row, the pairs
(submask of `avail`, submask-of-previous) sum to `3^n` over all masks; loosely `O(m · 4^n)`.
With `n ≤ 8` that is at most `8 · 65536 = 5·10^5` mask pairs. **Space O(2^n)** for one row's dict.
*Matching:* **Time O(V · E)** = `O(mn · mn)` — Kuhn runs one augmenting DFS per left vertex and
each DFS is `O(E)`; with `E ≤ 6·mn` this is `O((mn)²)` = 4096 at 8×8. **Space O(mn)**.
The matching version is the one that survives `n = 50`; the DP is the one that survives `m = 10^5`
with `n ≤ 8`. Different constraints, different winner.

## 5. Correctness / invariant proof

**Residual invariant.** Adding an edge creates the pair `(i, i^1)` with `cap[i] = c`,
`cap[i^1] = 0`. Every push does `cap[i] -= f; cap[i^1] += f`, so `cap[i] + cap[i^1] = c` always,
and `cap[i] >= 0` because `f <= min` over the path. Hence the flow `c − cap[i]` on edge `i` is
always in `[0, c]`. Conservation holds because a push adds `f` to every edge of an `s→t` path,
which for an internal vertex adds `f` to both an inflow and an outflow. ∎

**Max-flow min-cut.** Suppose the algorithm terminates: no `s→t` path in the residual graph.
Let `S` = residual-reachable from `s`, `T` = the rest; `s ∈ S`, `t ∈ T`. For every original edge
`u → v` with `u ∈ S`, `v ∈ T`: it must be **saturated** (`cap = 0`), else `v` would be reachable.
For every original edge `v → u` with `v ∈ T`, `u ∈ S`: it must carry **zero** flow, else its
reverse would have positive residual capacity and `v` would be reachable. So the net flow across
the cut equals the cut's capacity, and since net flow across any cut equals the total flow,
`flow = cap(S,T)`. Combined with the trivial `flow <= cap(any cut)`, both are optimal. ∎

This proof *is* the algorithm for extracting the cut: `min_cut_side` is one BFS on residual
capacities, and the randomised test in §3 checks that the extracted cut's capacity equals the
flow, on 600 networks.

**Edmonds–Karp's O(V·E²).** With BFS augmentation, `dist(s,v)` in the residual graph never
decreases across augmentations (standard exchange argument on shortest paths). An edge `(u,v)`
that is *critical* (saturated) on some augmenting path can only become critical again after
`dist(s,u)` has increased by at least 2 — because to un-saturate it, a later path must use
`(v,u)`, which requires `dist(s,v) = dist(s,u) − 1` at that time, versus `dist(s,v) =
dist(s,u) + 1` before. Distances are bounded by `V`, so each edge is critical `O(V)` times, and
each augmentation makes at least one edge critical: `O(V·E)` augmentations × `O(E)` per BFS. ∎

**Dinic's O(V²·E).** Each phase saturates a blocking flow in the level graph, after which
`dist(s,t)` strictly increases; since it is bounded by `V`, there are `< V` phases. Within a
phase, each DFS advance either reaches `t` (saturating ≥1 edge, `O(V)` work amortised over the
path) or retreats (permanently killing a vertex or advancing a never-rewinding `it[v]` pointer),
giving `O(V·E)` per phase. ∎ With unit capacities the phase count drops to `O(√V)`, which is the
Hopcroft–Karp bound for bipartite matching.

**König's theorem, constructively.** Let `M` be a maximum matching, `U` the unmatched left
vertices, and `Z` the set of vertices reachable from `U` by **alternating** paths (unmatched
edges going L→R, matched edges going R→L). Then `C = (L \ Z) ∪ (R ∩ Z)` is a vertex cover of
size `|M|`:

- *It is a cover.* Take an edge `(u,v)`, `u ∈ L`, `v ∈ R`. If `u ∉ Z` then `u ∈ C`. If `u ∈ Z`
  then either `(u,v) ∈ M` — but then `v ∈ Z` too (the alternating path reaching `u` arrived via
  its matched edge, i.e. from `v`, or `u ∈ U` and has no matched edge) — or `(u,v) ∉ M` and the
  alternating path extends to `v`, so `v ∈ Z`. Either way `v ∈ C`.
- *Its size is `|M|`.* Every vertex of `L \ Z` is matched (unmatched left vertices are in `U ⊆ Z`)
  and every vertex of `R ∩ Z` is matched (an unmatched right vertex in `Z` would give an
  augmenting path, contradicting maximality). No matched edge has both endpoints in `C`: if
  `u ∈ L \ Z` were matched to `v ∈ R ∩ Z`, the alternating path to `v` would continue along the
  matched edge to `u`, putting `u ∈ Z`. So `|C| <= |M|`; and `|C| >= |M|` because a cover must
  touch every matching edge. ∎

```python
def kuhn_matching(nl, nr, adj):
    matchR = [-1]*nr
    def try_aug(u, seen):
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                if matchR[v] == -1 or try_aug(matchR[v], seen):
                    matchR[v] = u
                    return True
        return False
    res = 0
    for u in range(nl):
        if try_aug(u, [False]*nr):
            res += 1
    return res, matchR


def konig_vertex_cover(nl, nr, adj):
    """Minimum vertex cover from a maximum matching. Returns (left_part, right_part)."""
    _, matchR = kuhn_matching(nl, nr, adj)
    matchL = [-1]*nl
    for v, u in enumerate(matchR):
        if u != -1:
            matchL[u] = v
    seenL = [False]*nl; seenR = [False]*nr
    st = [u for u in range(nl) if matchL[u] == -1]        # start from UNMATCHED left vertices
    for u in st:
        seenL[u] = True
    while st:
        u = st.pop()
        for v in adj[u]:
            if v != matchL[u] and not seenR[v]:           # walk an UNMATCHED edge L -> R
                seenR[v] = True
                w = matchR[v]                             # walk the MATCHED edge R -> L
                if w != -1 and not seenL[w]:
                    seenL[w] = True; st.append(w)
    return {u for u in range(nl) if not seenL[u]}, {v for v in range(nr) if seenR[v]}


from itertools import combinations

def brute_matching(nl, nr, adj):
    pairs = [(u, v) for u in range(nl) for v in adj[u]]
    for r in range(len(pairs), -1, -1):
        for sub in combinations(pairs, r):
            if len({u for u, _ in sub}) == r and len({v for _, v in sub}) == r:
                return r
    return 0


def brute_vertex_cover(nl, nr, adj):
    pairs = [(u, v) for u in range(nl) for v in adj[u]]
    verts = [('L', u) for u in range(nl)] + [('R', v) for v in range(nr)]
    for r in range(len(verts) + 1):
        for sub in combinations(verts, r):
            S = set(sub)
            if all(('L', u) in S or ('R', v) in S for u, v in pairs):
                return r
    return None


import random
random.seed(63)
for _ in range(500):
    nl, nr = random.randint(1, 5), random.randint(1, 5)
    adj = [[v for v in range(nr) if random.random() < 0.4] for _ in range(nl)]
    m = brute_matching(nl, nr, adj)
    assert kuhn_matching(nl, nr, adj)[0] == m, (nl, nr, adj)
    cl, cr = konig_vertex_cover(nl, nr, adj)
    assert all(u in cl or v in cr for u in range(nl) for v in adj[u]), (nl, nr, adj, cl, cr)
    assert len(cl) + len(cr) == m == brute_vertex_cover(nl, nr, adj), (nl, nr, adj)
print("Kuhn matching == brute force, and Konig's cover is a cover of exactly |M| vertices,")
print("on 500 random bipartite graphs")
```

## 6. Common mistakes, with counterexamples

**M1 — no reverse edges (a "greedy paths" flow).** This is the single conceptual mistake in
flow, and it is worth seeing fail. The code below is Ford–Fulkerson with DFS augmentation, with
one line switched on or off: `cap[e ^ 1] += d`, the undo. Everything else — the graph, the
search order, the augmenting paths — is identical, so the difference in output is caused by that
line and nothing else.

```python
def ford_fulkerson(n, edges, s, t, undo):
    """DFS augmentation. `undo=False` omits the residual reverse capacity and is WRONG."""
    g = [[] for _ in range(n)]
    to, cap = [], []
    for u, v, c in edges:
        g[u].append(len(to)); to.append(v); cap.append(c)
        g[v].append(len(to)); to.append(u); cap.append(0)
    def dfs(v, f, seen):
        if v == t:
            return f
        seen[v] = True
        for e in g[v]:
            w = to[e]
            if cap[e] > 0 and not seen[w]:
                d = dfs(w, min(f, cap[e]), seen)
                if d > 0:
                    cap[e] -= d
                    if undo:
                        cap[e ^ 1] += d          # <-- the whole difference
                    return d
        return 0
    flow = 0
    while True:
        f = dfs(s, float('inf'), [False]*n)
        if f == 0:
            return flow
        flow += f


E = [(0, 1, 1), (0, 2, 1), (1, 2, 1), (1, 3, 1), (2, 3, 1)]      # s = 0, t = 3
print("network (all capacities 1):", E)
print("  without the undo:", ford_fulkerson(4, E, 0, 3, False))
print("  with the undo   :", ford_fulkerson(4, E, 0, 3, True))
assert ford_fulkerson(4, E, 0, 3, False) == 1        # WRONG
assert ford_fulkerson(4, E, 0, 3, True) == 2         # the true maximum


from itertools import combinations
def brute_min_cut(n, edges, s, t):
    best = None
    others = [v for v in range(n) if v != s and v != t]
    for r in range(len(others) + 1):
        for sub in combinations(others, r):
            S = set(sub) | {s}
            c = sum(w for (u, v, w) in edges if u in S and v not in S)
            best = c if best is None else min(best, c)
    return best
print("  brute-force min cut (= true max flow):", brute_min_cut(4, E, 0, 3))
assert brute_min_cut(4, E, 0, 3) == 2
```

The DFS takes `0 → 1 → 2 → 3` first, saturating `0→1`, `1→2` and `2→3`. Without an undo, the
only remaining edges are `0→2` (whose continuation `2→3` is now full) and `1→3` (unreachable
because `0→1` is full): the algorithm stops at **1**. With the undo, the residual edge `2→1`
exists, so the next DFS finds `0 → 2 → 1 → 3` — which *cancels* the wasted `1→2` unit and reroutes
it — reaching the true maximum **2** (`0→1→3` and `0→2→3`). The reverse edge is not a pipe; it is
permission to change your mind.

**M2 — no current-arc pointer in Dinic.** Correct answers, quadratic blow-up: without `it[v]`,
every DFS rescans `g[v]` from index 0, turning the `O(V·E)` blocking flow into `O(V·E²)`. Same
amortisation lesson as Hierholzer's `ptr[v]`.

**M3 — building a bipartite conflict graph from a one-directional relation.** Verified in §4's
thought process and in this file's history: using only `(0,±1), (-1,±1)` for LC 1349 gives **4**
on sample 2 instead of **3**, because the edge `(0,0)–(1,1)` is never created. Always symmetrise.

**M4 — applying König to a non-bipartite graph.** Min vertex cover in a triangle is 2 and max
matching is 1. If you do not *prove* bipartiteness (a parity argument, or a 2-colouring), the
identity is simply false.

```python
def kuhn(nl, nr, adj):
    matchR = [-1]*nr
    def aug(u, seen):
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                if matchR[v] == -1 or aug(matchR[v], seen):
                    matchR[v] = u; return True
        return False
    return sum(aug(u, [False]*nr) for u in range(nl))

from itertools import combinations
# triangle 0-1, 1-2, 2-0 : NOT bipartite
tri = [(0,1),(1,2),(2,0)]
def brute_cover(n, edges):
    for r in range(n+1):
        for sub in combinations(range(n), r):
            S=set(sub)
            if all(u in S or v in S for u,v in edges): return r
def brute_match(n, edges):
    for r in range(len(edges), -1, -1):
        for sub in combinations(edges, r):
            vs=[x for e in sub for x in e]
            if len(set(vs))==2*r: return r
    return 0
print("triangle: min vertex cover =", brute_cover(3, tri), " max matching =", brute_match(3, tri))
assert brute_cover(3, tri) == 2 and brute_match(3, tri) == 1     # Konig would claim they are equal
print("Konig fails on odd cycles -- prove bipartiteness before using it")
```

**M5 — expecting flow to solve *weighted* matching.** Max flow maximises the **number** of units,
not their value. "Maximum total compatibility" needs min-cost max-flow or the Hungarian
algorithm; at `n ≤ 12`–`20`, bitmask DP is easier and is what LeetCode expects (LC 1947).

**M6 — recursion in Kuhn on a large graph.** `try_aug` recurses to depth `|L|`. Fine at 64 seats;
convert to an explicit stack, or switch to Dinic, beyond ~1000 left vertices.

## 7. Interview variations

- **Maximum bipartite matching, stated plainly** (LC 1820 *Maximum Number of Accepted
  Invitations*): an `m × n` grid where `grid[i][j] == 1` means boy `i` can invite girl `j`; each
  boy invites at most one girl and each girl accepts at most one. Maximise the number of
  accepted invitations. This is max matching verbatim; both Kuhn and unit-capacity Dinic solve
  it, and it is the cleanest problem to practise the reduction on.

```python
from collections import deque
import random


def kuhn_matching(nl, nr, adj):
    matchR = [-1]*nr
    def try_aug(u, seen):
        for v in adj[u]:
            if not seen[v]:
                seen[v] = True
                if matchR[v] == -1 or try_aug(matchR[v], seen):
                    matchR[v] = u; return True
        return False
    return sum(try_aug(u, [False]*nr) for u in range(nl))


class Dinic:
    def __init__(self, n):
        self.n = n; self.g = [[] for _ in range(n)]; self.to = []; self.cap = []
    def add_edge(self, u, v, c):
        self.g[u].append(len(self.to)); self.to.append(v); self.cap.append(c)
        self.g[v].append(len(self.to)); self.to.append(u); self.cap.append(0)
    def _bfs(self, s, t):
        self.level = [-1]*self.n; self.level[s] = 0; q = deque([s])
        while q:
            v = q.popleft()
            for e in self.g[v]:
                if self.cap[e] > 0 and self.level[self.to[e]] < 0:
                    self.level[self.to[e]] = self.level[v] + 1; q.append(self.to[e])
        return self.level[t] >= 0
    def _dfs(self, s, t):
        total = 0
        while True:
            stack = [s]; path = []
            while stack:
                v = stack[-1]
                if v == t:
                    f = min(self.cap[e] for e in path)
                    for e in path:
                        self.cap[e] -= f; self.cap[e ^ 1] += f
                    total += f
                    cut = next(i for i, e in enumerate(path) if self.cap[e] == 0)
                    del stack[cut+1:]; del path[cut:]
                    continue
                adv = False
                while self.it[v] < len(self.g[v]):
                    e = self.g[v][self.it[v]]; w = self.to[e]
                    if self.cap[e] > 0 and self.level[w] == self.level[v] + 1:
                        stack.append(w); path.append(e); adv = True; break
                    self.it[v] += 1
                if not adv:
                    self.level[v] = -1; stack.pop()
                    if path: path.pop()
                    if not stack: return total
    def max_flow(self, s, t):
        f = 0
        while self._bfs(s, t):
            self.it = [0]*self.n
            f += self._dfs(s, t)
        return f


def maximumInvitations(grid):
    """LC 1820 — maximum bipartite matching, via Kuhn."""
    m, n = len(grid), len(grid[0])
    adj = [[j for j in range(n) if grid[i][j]] for i in range(m)]
    return kuhn_matching(m, n, adj)


def maximumInvitations_flow(grid):
    """The same answer as unit-capacity max flow: s -> boy -> girl -> t."""
    m, n = len(grid), len(grid[0])
    s, t = m + n, m + n + 1
    D = Dinic(m + n + 2)
    for i in range(m):
        D.add_edge(s, i, 1)                    # each boy invites at most one girl
    for j in range(n):
        D.add_edge(m + j, t, 1)                # each girl accepts at most one
    for i in range(m):
        for j in range(n):
            if grid[i][j]:
                D.add_edge(i, m + j, 1)
    return D.max_flow(s, t)


from itertools import combinations
def brute_invitations(grid):
    m, n = len(grid), len(grid[0])
    pairs = [(i, j) for i in range(m) for j in range(n) if grid[i][j]]
    for r in range(min(m, n), -1, -1):
        for sub in combinations(pairs, r):
            if len({i for i, _ in sub}) == r and len({j for _, j in sub}) == r:
                return r
    return 0

assert maximumInvitations([[1,1,1],[1,0,1],[0,0,1]]) == 3
assert maximumInvitations([[1,0,1,0],[1,0,0,0],[0,0,1,0],[1,1,1,0]]) == 3
random.seed(71)
for _ in range(400):
    m, n = random.randint(1, 5), random.randint(1, 5)
    g = [[1 if random.random() < 0.4 else 0 for _ in range(n)] for _ in range(m)]
    w = brute_invitations(g)
    assert maximumInvitations(g) == w, g
    assert maximumInvitations_flow(g) == w, g
print("LC 1820: Kuhn == unit-capacity Dinic == brute force on 400 random grids")
```

- **Minimum path cover of a DAG** (partition the vertices into the fewest vertex-disjoint paths):
  answer = `V − maximum bipartite matching` on the "split each vertex into out-copy and
  in-copy" graph. Same identity family as König.
- **Vertex capacities / vertex min cut**: split `v` into `v_in → v_out` with capacity 1 (or the
  vertex's capacity); now edge cuts are vertex cuts. This is how "minimum nodes to remove to
  disconnect s and t" becomes a flow problem — and it is the honest answer to the
  articulation-point anti-signal in Pattern 2.
- **Project selection / maximum closure**: profits on the source side, costs on the sink side,
  infinite-capacity dependency edges; the answer is `Σ(positive profits) − min cut`. This is
  where "either pay A or lose B" problems live.
- **Multiple sources/sinks**: add a super-source with infinite-capacity edges to all sources.
- **Edge-disjoint paths** between `s` and `t`: unit capacities; max flow = the number of
  edge-disjoint paths (Menger's theorem). Vertex-disjoint: split vertices first.
- **Hopcroft–Karp**: Dinic on the unit-capacity matching network, `O(E√V)`. Worth naming; the
  Dinic code above already achieves the bound without any change.
- **Edmonds–Karp**, for completeness — it is Ford–Fulkerson with a BFS, about 20 lines, and it is
  what you write if you cannot remember Dinic. It is fast enough for most interview-sized
  networks and its bound (`O(V·E²)`, derived in §5) is capacity-independent, which plain
  Ford–Fulkerson's is not.

```python
from collections import deque
import random


class EdmondsKarp:
    """Ford-Fulkerson with BFS augmentation. O(V*E^2)."""
    def __init__(self, n):
        self.n = n; self.g = [[] for _ in range(n)]; self.to = []; self.cap = []
    def add_edge(self, u, v, c):
        self.g[u].append(len(self.to)); self.to.append(v); self.cap.append(c)
        self.g[v].append(len(self.to)); self.to.append(u); self.cap.append(0)
    def max_flow(self, s, t):
        flow = 0
        while True:
            par = [-1]*self.n; par[s] = -2
            q = deque([s]); found = False
            while q and not found:
                v = q.popleft()
                for e in self.g[v]:
                    w = self.to[e]
                    if self.cap[e] > 0 and par[w] == -1:
                        par[w] = e
                        if w == t:
                            found = True; break
                        q.append(w)
            if not found:
                return flow
            f = float('inf'); v = t
            while v != s:                                   # walk back along par edges
                e = par[v]; f = min(f, self.cap[e]); v = self.to[e ^ 1]
            v = t
            while v != s:
                e = par[v]; self.cap[e] -= f; self.cap[e ^ 1] += f; v = self.to[e ^ 1]
            flow += f


class Dinic:
    def __init__(self, n):
        self.n = n; self.g = [[] for _ in range(n)]; self.to = []; self.cap = []
    def add_edge(self, u, v, c):
        self.g[u].append(len(self.to)); self.to.append(v); self.cap.append(c)
        self.g[v].append(len(self.to)); self.to.append(u); self.cap.append(0)
    def _bfs(self, s, t):
        self.level = [-1]*self.n; self.level[s] = 0; q = deque([s])
        while q:
            v = q.popleft()
            for e in self.g[v]:
                if self.cap[e] > 0 and self.level[self.to[e]] < 0:
                    self.level[self.to[e]] = self.level[v] + 1; q.append(self.to[e])
        return self.level[t] >= 0
    def _dfs(self, s, t):
        total = 0
        while True:
            stack = [s]; path = []
            while stack:
                v = stack[-1]
                if v == t:
                    f = min(self.cap[e] for e in path)
                    for e in path:
                        self.cap[e] -= f; self.cap[e ^ 1] += f
                    total += f
                    cut = next(i for i, e in enumerate(path) if self.cap[e] == 0)
                    del stack[cut+1:]; del path[cut:]
                    continue
                adv = False
                while self.it[v] < len(self.g[v]):
                    e = self.g[v][self.it[v]]; w = self.to[e]
                    if self.cap[e] > 0 and self.level[w] == self.level[v] + 1:
                        stack.append(w); path.append(e); adv = True; break
                    self.it[v] += 1
                if not adv:
                    self.level[v] = -1; stack.pop()
                    if path: path.pop()
                    if not stack: return total
    def max_flow(self, s, t):
        f = 0
        while self._bfs(s, t):
            self.it = [0]*self.n
            f += self._dfs(s, t)
        return f


random.seed(73)
for _ in range(800):
    n = random.randint(2, 9)
    edges = []; seen = set()
    for _ in range(random.randint(1, 20)):
        u, v = random.randrange(n), random.randrange(n)
        if u != v and (u, v) not in seen:
            seen.add((u, v)); edges.append((u, v, random.randint(0, 12)))
    A, B = EdmondsKarp(n), Dinic(n)
    for u, v, c in edges:
        A.add_edge(u, v, c); B.add_edge(u, v, c)
    assert A.max_flow(0, n-1) == B.max_flow(0, n-1), (n, edges)
print("Edmonds-Karp == Dinic on 800 random networks")
```

## 8. Practice problems — NO solutions

**Entry ticket**
- 785. Is Graph Bipartite?
- 886. Possible Bipartition

**Core**
- 1820. Maximum Number of Accepted Invitations (premium)
- 1349. Maximum Students Taking Exam
- 2123. Minimum Operations to Remove Adjacent Ones in Matrix (premium — König in disguise)
- 1595. Minimum Cost to Connect Two Groups of Points (contrast: this one wants bitmask DP)

**Stretch**
- 1947. Maximum Compatibility Score Sum (weighted — compare bitmask DP with Hungarian)
- Codeforces 1592F / classic project-selection min-cut problems
- SPOJ MATCHING (plain maximum bipartite matching at scale — forces Hopcroft–Karp)
- SPOJ FASTFLOW (forces a correct Dinic)
- UVa 11045 My T-shirt suits me; UVa 10080 Gopher II (matching modelling drills)
---

# Pattern 10 — Topological-order DP on DAGs

## 1. Intuition, no code

On a DAG, "process the vertices in an order where every vertex comes after all its
predecessors" makes any *forward* recurrence trivially well founded. There are no cycles, so
there is nothing circular; the topological order **is** the DP order.

That gives three linear-time answers to questions that are hard or impossible on general graphs:

| question | on a DAG | on a general graph |
|---|---|---|
| longest path | Θ(V+E) topological DP | NP-hard |
| number of paths from `s` to `t` | Θ(V+E) | infinite if a cycle is on an s–t path |
| shortest path with **negative** weights | Θ(V+E) | Bellman–Ford, Θ(V·E) |

The single most useful mental adjustment: **Kahn's algorithm is not a preprocessing step
followed by a DP. It is the DP.** Each time you decrement a neighbour's in-degree you are also
in exactly the right place to relax the edge into it. Writing "topological sort, then loop over
the order" is fine, but fusing them removes a pass and removes the chance of using the order in
the wrong direction.

For a *maximum* over paths, the recurrence has two equivalent forms and it is worth knowing
which one you are writing:

- **push** (relax forward): when `v` is finalised, do `dp[w] = max(dp[w], dp[v] + weight)` for
  every out-neighbour `w`. Natural with Kahn's queue.
- **pull** (collect backward): `dp[v] = w[v] + max(dp[u] for u in successors)`, evaluated in
  *reverse* topological order. Natural after Tarjan (Pattern 4), whose ids are already reversed.

## 2. Recognition — how to spot it

- The graph is a **DAG**, or you can argue it is: dependencies, prerequisites, strictly
  increasing values along edges, `i → j` only when `i < j`, a partial order.
- The question is **longest / shortest / count / sum over paths**, or "when does everything
  finish".
- Phrases: "prerequisites", "course", "you can only do X after Y", "the minimum time to
  complete all", "the number of ways to reach", "longest chain of…".

**Looks applicable but is not:**

- *"Longest increasing subsequence"* — you *can* model it as a DAG longest path (`i → j` when
  `i < j` and `a[i] < a[j]`), but that graph has `O(n²)` edges and patience sorting solves it in
  `O(n log n)` (file 24). The DAG framing is a good way to *understand* the DP and a bad way to
  implement it.
- *"Longest path in a graph that might have cycles"* — condense first (Pattern 4), or the answer
  is unbounded.
- *"Course schedule"* asking only *whether* an order exists — that is topological sort alone,
  no DP.
- *"Shortest path with non-negative weights on a general graph"* — Dijkstra; the DAG trick buys
  nothing unless the graph really is acyclic.

## 3. Minimal template, derived from the invariant

**Invariant.** A vertex is pushed onto the queue **exactly when** its in-degree reaches 0, which
happens exactly when all of its predecessors have been finalised. Therefore, at the moment `v`
is popped, `dp[v]` has already received a relaxation from every predecessor and is final.

Everything follows:

1. Compute in-degrees in one pass over the edges.
2. Seed the queue with all in-degree-0 vertices, and seed their `dp` with the base case.
3. Pop `v` (its `dp` is final), relax every out-edge, decrement, and push on zero.
4. If fewer than `V` vertices were popped, the graph had a cycle — Kahn detects it for free.
5. The answer is `max`/`sum` over `dp`, not `dp[last]`, unless a unique sink is guaranteed.

```python
from collections import deque
import random


def topo_order(n, adj):
    indeg = [0]*n
    for u in range(n):
        for v in adj[u]:
            indeg[v] += 1
    q = deque(v for v in range(n) if indeg[v] == 0)
    order = []
    while q:
        v = q.popleft(); order.append(v)
        for w in adj[v]:
            indeg[w] -= 1
            if indeg[w] == 0:
                q.append(w)
    return order if len(order) == n else None       # rule 4: None means there is a cycle


def dag_longest_path_nodes(n, adj, w):
    """Longest path measured by node weights; max over all endpoints."""
    order = topo_order(n, adj)
    dp = list(w)                                    # rule 2: a path may start anywhere
    for v in order:
        for u in adj[v]:
            dp[u] = max(dp[u], dp[v] + w[u])        # rule 3: push
    return max(dp)                                  # rule 5


def dag_count_paths(n, adj, s, t):
    order = topo_order(n, adj)
    cnt = [0]*n
    cnt[s] = 1
    for v in order:
        if cnt[v]:
            for u in adj[v]:
                cnt[u] += cnt[v]
    return cnt[t]


def dag_shortest(n, adj_w, s):
    """Shortest path from s in a DAG; NEGATIVE weights are fine. Theta(V+E)."""
    adj = [[v for v, _ in adj_w[u]] for u in range(n)]
    order = topo_order(n, adj)
    INF = float('inf')
    dist = [INF]*n
    dist[s] = 0
    for v in order:
        if dist[v] < INF:
            for u, c in adj_w[v]:
                if dist[v] + c < dist[u]:
                    dist[u] = dist[v] + c
    return dist


def brute_count_paths(n, adj, s, t):
    if s == t:
        return 1
    return sum(brute_count_paths(n, adj, w, t) for w in adj[s])

def brute_shortest(n, adj_w, s):
    INF = float('inf'); dist = [INF]*n; dist[s] = 0
    for _ in range(n):                              # Bellman-Ford; valid, a DAG has no cycles
        for u in range(n):
            for v, c in adj_w[u]:
                if dist[u] + c < dist[v]:
                    dist[v] = dist[u] + c
    return dist

def brute_longest_nodes(n, adj, w):
    best = 0
    def rec(v, acc):
        nonlocal best
        best = max(best, acc)
        for u in adj[v]:
            rec(u, acc + w[u])
    for s in range(n):
        rec(s, w[s])
    return best

def random_dag(n, p=0.35):
    perm = list(range(n)); random.shuffle(perm)
    adj = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if random.random() < p:
                adj[perm[i]].append(perm[j])
    return adj


random.seed(71)
for _ in range(1500):
    n = random.randint(1, 8)
    adj = random_dag(n)
    w = [random.randint(1, 9) for _ in range(n)]
    assert topo_order(n, adj) is not None
    assert dag_longest_path_nodes(n, adj, w) == brute_longest_nodes(n, adj, w), (adj, w)
    assert dag_count_paths(n, adj, 0, n-1) == brute_count_paths(n, adj, 0, n-1), (adj,)
    adj_w = [[(v, random.randint(-5, 9)) for v in adj[u]] for u in range(n)]
    assert dag_shortest(n, adj_w, 0) == brute_shortest(n, adj_w, 0), (adj_w,)
print("DAG topological DP (longest path, path count, shortest with negatives) ==")
print("exhaustive / Bellman-Ford brute force on 1500 random DAGs")
```

## 4. Worked example — LC 2050 *Parallel Courses III*

**a. Problem.** `n` courses `1..n`; `relations[i] = [prev, next]` means `prev` must be completed
before `next` begins; `time[i]` is the months course `i+1` takes. You may take any number of
courses **simultaneously**, provided their prerequisites are done. Return the minimum months to
complete all courses. Constraints: `1 <= n <= 5·10^4`,
`0 <= relations.length <= min(n·(n-1)/2, 5·10^4)`, the graph is a **DAG**.

**Thought process — what actually goes through your head, in order:**

1. *"Any number of courses simultaneously"* is the sentence that decides everything. It means
   there is no resource contention at all — no scheduling, no bin packing. Each course starts
   the instant its last prerequisite finishes, and it finishes `time[i]` later. So the answer is
   a pure dependency computation and not an optimisation. Whenever a scheduling problem says
   "unlimited parallelism", the optimisation disappears.
2. *First idea: simulate month by month.* Keep a set of running courses, tick the clock, start
   whatever becomes available. Correct, and the total time is the **answer** in months, which
   the constraints do not bound — `time[i] <= 10^4` and `n = 5·10^4`, so the answer can be
   `5·10^8` months. Simulating a month at a time is not an algorithm. **Killed by the answer's
   magnitude**, which is a failure mode worth naming: the loop is over *time*, and time is not
   the input size.
3. *Second idea: the finish time of a course is `time[i]` plus the finish time of its slowest
   prerequisite.* `finish[v] = time[v] + max(finish[u] : u → v)`, with `max` over an empty set
   being 0. That is a recurrence on a DAG, so it is well founded, and the answer is
   `max(finish)`. Now the only question is evaluation order.
4. *Third consideration — memoised DFS or Kahn?* Memoised DFS is the shortest to write and dies
   on a 5·10⁴-long chain (`RecursionError`). Kahn's algorithm is iterative and, better, the
   decrement step is exactly where the relaxation belongs: when I decrement `indeg[u]` from an
   edge `v → u`, I already know `finish[v]` is final, so I fold it into `finish[u]` right there.
   One pass, no separate order array. The cue: **"dependencies + a value that accumulates along
   edges" → fuse the DP into Kahn's queue.**
5. *One thing I check before submitting:* the answer is `max(finish)` over all courses, not
   `finish` of the last-popped course. Multiple sinks are the norm here, and taking the wrong one
   is a silent wrong answer on any input with two independent chains.

**b. Brute force.** For each course, DFS all its prerequisite chains and take the maximum total.
**Time O(n · paths)** — exponential in the worst case (a "diamond stack" DAG has 2^(n/2) paths);
**space O(n)**. Memoising it makes it linear but reintroduces recursion depth.

**c. The key observation.** With unlimited parallelism, `finish[v] = time[v] + max(finish[u])`
over the predecessors `u`. This is a DAG recurrence, evaluable in topological order in one pass.

**d. Derivation.** Build `adj` and `indeg`. Seed `finish[v] = time[v]` for every `indeg == 0`
vertex and queue them. Pop `v`, and for each out-neighbour `u`:
`finish[u] = max(finish[u], finish[v] + time[u])`, then decrement and push at 0. Answer
`max(finish)`.

**e. Dry run** on `n = 5`, `relations = [[1,5],[2,5],[3,5],[3,4],[4,5]]`,
`time = [1,2,3,4,5]` (answer 12). 0-indexed: edges `0→4, 1→4, 2→4, 2→3, 3→4`.

| step | queue | pop | updates | `finish` |
|---|---|---|---|---|
| 0 | `[0,1,2]` (indeg 0) | — | seed | `[1,2,3,0,0]` |
| 1 | `[1,2]` | 0 | `finish[4] = max(0, 1+5) = 6`; `indeg[4] 3→2` | `[1,2,3,0,6]` |
| 2 | `[2]` | 1 | `finish[4] = max(6, 2+5) = 7`; `indeg[4] 2→1` | `[1,2,3,0,7]` |
| 3 | `[]` | 2 | `finish[4] = max(7, 3+5) = 8`; `indeg[4] 1→0`… but also `finish[3] = 3+4 = 7`; `indeg[3] 1→0` → push 3 | `[1,2,3,7,8]` |
| 4 | `[3]` (and 4 once its indeg hits 0) | 3 | `finish[4] = max(8, 7+5) = 12`; `indeg[4] → 0` → push 4 | `[1,2,3,7,12]` |
| 5 | `[4]` | 4 | no out-edges | `[1,2,3,7,12]` |
| — | | | `max(finish)` | **12** |

Watch step 3 carefully: course 4 (0-indexed) had in-degree 3 from `{0,1,2}` **plus** 1 from `3`,
so `indeg[4] = 4`, not 3 — the table above shows the counter reaching 0 only at step 4, after
the longest chain `2 → 3 → 4` has been resolved. That is exactly the guarantee the invariant
gives: `finish[4]` is not read until every predecessor is final.

**f. Code.**

```python
from collections import deque

def minimumTime(n, relations, time):
    """LC 2050 — longest weighted path in a DAG, fused into Kahn's algorithm."""
    adj = [[] for _ in range(n)]
    indeg = [0]*n
    for a, b in relations:
        adj[a-1].append(b-1); indeg[b-1] += 1
    finish = [0]*n
    q = deque()
    for v in range(n):
        if indeg[v] == 0:
            finish[v] = time[v]; q.append(v)
    while q:
        v = q.popleft()                                  # finish[v] is final here
        for u in adj[v]:
            if finish[v] + time[u] > finish[u]:
                finish[u] = finish[v] + time[u]
            indeg[u] -= 1
            if indeg[u] == 0:
                q.append(u)
    return max(finish)                                   # multiple sinks are normal


assert minimumTime(3, [[1,3],[2,3]], [3,2,5]) == 8
assert minimumTime(5, [[1,5],[2,5],[3,5],[3,4],[4,5]], [1,2,3,4,5]) == 12
assert minimumTime(1, [], [7]) == 7
assert minimumTime(3, [], [4, 9, 2]) == 9                # three independent courses

# a 50000-long chain: recursion would die, and the answer is the sum of the chain
N = 50000
rel = [[i, i+1] for i in range(1, N)]
assert minimumTime(N, rel, [1]*N) == N

# brute force cross-check on small random DAGs
import random, itertools
def brute_minimum_time(n, relations, time):
    pre = [[] for _ in range(n)]
    for a, b in relations:
        pre[b-1].append(a-1)
    memo = {}
    def f(v):
        if v in memo: return memo[v]
        memo[v] = time[v] + max((f(u) for u in pre[v]), default=0)
        return memo[v]
    return max(f(v) for v in range(n))

random.seed(77)
for _ in range(2000):
    n = random.randint(1, 7)
    perm = list(range(1, n+1)); random.shuffle(perm)
    rels = [[perm[i], perm[j]] for i in range(n) for j in range(i+1, n) if random.random() < 0.4]
    t = [random.randint(1, 9) for _ in range(n)]
    assert minimumTime(n, rels, t) == brute_minimum_time(n, rels, t), (n, rels, t)
print("LC 2050 == recursive prerequisite brute force on 2000 random DAGs, plus a 50000-chain")
```

**g. Complexity.** **Time Θ(V+E)** — in-degrees are one pass over the edges; the queue pops each
vertex exactly once and each edge is relaxed exactly once (when its tail is popped).
**Space Θ(V+E)** — the adjacency lists, plus three O(V) arrays and a queue of ≤ V entries.

## 5. Correctness / invariant proof

**Kahn's invariant.** `v` enters the queue exactly when `indeg[v]` reaches 0, i.e. after every
predecessor has been popped. *Proof:* `indeg[v]` starts as the number of predecessors and is
decremented exactly once per predecessor, at the moment that predecessor is popped. ∎

**The DP is correct.** By induction on pop order: when `v` is popped, every predecessor `u` was
popped earlier, and at that moment the algorithm applied `dp[v] ← f(dp[v], dp[u])`. By induction
each `dp[u]` was final. Since `f` is applied once per incoming edge and the recurrence is a
fold over exactly the incoming edges, `dp[v]` is final when popped. ∎

**Exhaustive and non-overlapping.** Every path into `v` ends with some edge `u → v`, and the fold
ranges over all such `u`; so no path is missed. No path is double-counted for `max` (idempotent)
and, for the counting DP, each path is counted exactly once because it has exactly one last
edge. ∎

**Cycle detection is free.** If a cycle exists, every vertex on it keeps a positive in-degree
forever, so fewer than `V` vertices are popped. Conversely, in a DAG some vertex has in-degree 0
at every stage (take a maximal path backwards), so all `V` are popped. ∎

**Why negative weights are fine here.** Dijkstra's proof needs non-negativity because it settles
vertices by distance order; the DAG DP settles by *topological* order, which is fixed by the
graph's structure, not by the weights. No weight can create a shorter route back into an
already-finalised vertex, because there are no back edges at all. ∎

## 6. Common mistakes, with counterexamples

**M1 — returning `dp` of the last popped vertex instead of `max(dp)`.**

```python
from collections import deque

def minimumTime_max(n, relations, time):
    adj = [[] for _ in range(n)]; indeg = [0]*n
    for a, b in relations:
        adj[a-1].append(b-1); indeg[b-1] += 1
    finish = [0]*n; q = deque()
    for v in range(n):
        if indeg[v] == 0:
            finish[v] = time[v]; q.append(v)
    last = 0
    while q:
        v = q.popleft(); last = v
        for u in adj[v]:
            finish[u] = max(finish[u], finish[v] + time[u])
            indeg[u] -= 1
            if indeg[u] == 0:
                q.append(u)
    return max(finish), finish[last]

n, rel, t = 3, [], [4, 9, 2]                 # three independent courses, no relations
print("max(finish) =", minimumTime_max(n, rel, t)[0],
      "   finish[last popped] =", minimumTime_max(n, rel, t)[1])
assert minimumTime_max(n, rel, t) == (9, 2)  # the last popped course is the 2-month one
```

Three independent courses of 4, 9 and 2 months. The answer is **9**; the last vertex popped is
course 3, giving **2**. Any input with more than one sink exposes this.

**M2 — using a memoised recursive DFS.** Correct, and `RecursionError` on the 5·10⁴-long chain
that the constraints explicitly permit. The `minimumTime` block above includes that chain as a
test for exactly this reason.

**M3 — running the DP in the wrong direction.** If the recurrence *pulls* from successors, the
loop must run in **reverse** topological order. With Tarjan's SCC ids that is `for c in
range(ncomp)`; with Kahn's order it is `reversed(order)`. Getting it backwards reads
uninitialised zeros and returns a plausible, smaller number.

**M4 — assuming the graph is a DAG.** LC 2050 guarantees it; LC 1857 does not, and returns `-1`
on a cycle. Kahn tells you for free (`len(order) < n`) — use it rather than assuming.

**M5 — counting paths with `int` overflow.** Not a Python problem (arbitrary precision), but if
the problem asks modulo `10^9 + 7`, take the modulus inside the accumulation, not at the end.

## 7. Interview variations

- **LC 1857 Largest Color Value in a Directed Graph** — the same skeleton carrying **26 counters**
  per vertex instead of one number, plus Kahn's free cycle detection:

```python
from collections import deque

def largestPathValue(colors, edges):
    """LC 1857. dp[v] = for each colour, the max count on any path ending at v."""
    n = len(colors)
    adj = [[] for _ in range(n)]; indeg = [0]*n
    for a, b in edges:
        adj[a].append(b); indeg[b] += 1
    cnt = [[0]*26 for _ in range(n)]
    q = deque(v for v in range(n) if indeg[v] == 0)
    seen = 0; best = 0
    while q:
        v = q.popleft(); seen += 1
        cnt[v][ord(colors[v]) - 97] += 1          # add v's own colour once v is final
        best = max(best, max(cnt[v]))
        for u in adj[v]:
            cu, cv = cnt[u], cnt[v]
            for c in range(26):
                if cv[c] > cu[c]:
                    cu[c] = cv[c]
            indeg[u] -= 1
            if indeg[u] == 0:
                q.append(u)
    return best if seen == n else -1               # a cycle means fewer than n pops

assert largestPathValue("abaca", [[0,1],[0,2],[2,3],[3,4]]) == 3
assert largestPathValue("a", [[0,0]]) == -1
assert largestPathValue("hhqhuqhqff",
                        [[0,1],[0,2],[2,3],[3,4],[3,5],[5,6],[2,7],[6,7],[7,8],[3,8],[5,9],[8,9]]) == 3
print("LC 1857 ok (topological DP carrying 26 counters, with free cycle detection)")
```

- **Counting paths modulo p** (LC 1976 *Number of Ways to Arrive at Destination*): first run
  Dijkstra to get shortest distances, then the "shortest-path DAG" (edges with
  `dist[u] + w == dist[v]`) is acyclic, and the count is a topological DP on it. This
  "Dijkstra, then DP on the tight edges" combination is worth remembering as its own move.
- **Longest path with edge weights** — the same DP with `dp[u] = max(dp[u], dp[v] + w(v,u))`.
- **Minimum number of "levels"** (LC 1136 Parallel Courses) — the number of Kahn *layers*, i.e.
  process the queue in `len(q)` chunks.
- **Lexicographically smallest topological order** — replace the deque with a heap; `O((V+E) log V)`.
- **All topological orders / counting them** — `O(2^V · V)` subset DP; only for `V ≤ 20`.
- **A DAG on states, not vertices** — most DP *is* this: the state graph of a knapsack or an
  interval DP is a DAG, and "process in topological order" is why the loop bounds are what they
  are (file 24).

## 8. Practice problems — NO solutions

**Entry ticket**
- 207. Course Schedule
- 210. Course Schedule II
- 1136. Parallel Courses

**Core**
- 2050. Parallel Courses III
- 1857. Largest Color Value in a Directed Graph
- 1976. Number of Ways to Arrive at Destination
- 851. Loud and Rich

**Stretch**
- 329. Longest Increasing Path in a Matrix (implicit DAG, memoised)
- 2392. Build a Matrix With Conditions (two independent topological sorts)
- 1948. Delete Duplicate Folders in System (different, but the same "process children first" discipline)
- Codeforces 721C. Journey (DAG DP with two objectives)

---

# Pattern 11 — MST extras: second-best, forced and forbidden edges

## 1. Intuition, no code

Kruskal and Prim are assumed (file 20-22). Everything here rests on two facts that make every
MST question mechanical:

> **Cut property.** For any partition of the vertices into two non-empty sets, the **lightest**
> edge crossing the partition is in **some** MST. (If it is strictly lightest, it is in **every**
> MST.)
>
> **Cycle property.** For any cycle, the **heaviest** edge on it is in **no** MST, unless it ties
> for heaviest. (Otherwise: remove it from an MST containing it, and the cycle gives a lighter
> replacement.)

From those two, everything below is a two-line argument.

- **Is edge `e` in *some* MST?** By the cut property, yes iff `e` is a lightest edge across some
  cut — equivalently, iff after adding all edges strictly lighter than `w(e)`, the endpoints of
  `e` are still in different components.
- **Is edge `e` in *every* MST?** Iff removing it increases the MST weight (or disconnects the
  graph). Equivalently, iff `e` is the unique lightest edge across some cut.
- **Second-best MST.** Any spanning tree different from the MST is obtained from *some* MST by
  swapping one non-tree edge in and one tree edge out (an exchange argument, §5). So: for every
  non-tree edge `e = (u,v,w)`, the best swap replaces the **heaviest edge on the tree path from
  `u` to `v`** — because that edge is exactly what `e` can legally displace (the cycle property
  applied to the cycle `e` closes). Minimise `W + w(e) − maxEdgeOnPath(u,v)` over non-tree `e`.
- **MST containing a forced edge.** Union its endpoints first, add its weight, then run Kruskal
  on the rest. The result is optimal among trees containing `e` — the cut property still governs
  everything else.
- **Boruvka.** A third MST algorithm: repeatedly, *every* component simultaneously selects its
  own cheapest outgoing edge, and all of them are added. Each round at least halves the number
  of components, so there are `O(log V)` rounds at `O(E)` each. Its value is not speed but that
  it **never needs the edge list** — only an oracle for "the cheapest edge leaving this set",
  which is why it is the algorithm for MSTs over implicit graphs (XOR-tries, geometric
  neighbours).

## 2. Recognition — how to spot it

- "which roads/cables **must** be built in every optimal plan" → critical edges (in every MST);
- "which **could** be part of an optimal plan" → pseudo-critical (in some MST);
- "the second cheapest way to connect everything" → second-best MST;
- "you must use this road; now minimise the rest" → forced edge;
- "minimise the maximum edge on a path" → the MST is the answer (the minimax path between any
  two vertices runs along the MST);
- "the graph is complete with `10^5` points and the weight is XOR / Manhattan distance" → Boruvka
  with a structure, because `E = 5·10^9` cannot be enumerated.

**Looks applicable but is not:**

- *"Minimum cost to connect all points" with an explicit small `n`* (LC 1584) — plain Prim on the
  dense complete graph, `O(n²)`. No extras needed.
- *"Shortest path"* — MST minimises total weight, **not** pairwise distances. The MST path between
  two vertices is generally not the shortest path. This confusion is common enough to be worth a
  sentence in an interview.
- *"Minimum spanning **arborescence**" (directed)* — Chu–Liu/Edmonds, a different algorithm.
  Kruskal is simply wrong on directed graphs.

## 3. Minimal template, derived from the invariant

The one primitive worth having: **Kruskal with an optional forced edge and an optional banned
edge**, because it answers four different questions with one function.

1. `forced`: union its endpoints and add its weight *before* the sorted loop. Everything after
   respects the cut property with that edge already contracted.
2. `banned`: skip it in the loop.
3. Return `None` when the DSU does not end with one component — "disconnected" must be
   distinguishable from "expensive", because for the critical-edge test the two mean the same
   thing but for everything else they do not.

```python
class DSU:
    def __init__(self, n):
        self.p = list(range(n)); self.r = [0]*n; self.count = n
    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]; x = self.p[x]     # path halving
        return x
    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        if self.r[a] < self.r[b]:
            a, b = b, a
        self.p[b] = a
        if self.r[a] == self.r[b]:
            self.r[a] += 1
        self.count -= 1
        return True


def kruskal(n, edges, forced=None, banned=None):
    """edges: list of (w, u, v). Returns (weight, used-index-set), or (None, None) if disconnected."""
    d = DSU(n); total = 0; used = set()
    if forced is not None:                      # rule 1
        w, u, v = edges[forced]
        d.union(u, v); total += w; used.add(forced)
    for i in sorted(range(len(edges)), key=lambda i: edges[i][0]):
        if i == forced or i == banned:          # rule 2
            continue
        w, u, v = edges[i]
        if d.union(u, v):
            total += w; used.add(i)
    return (total, used) if d.count == 1 else (None, None)      # rule 3


E = [(1, 0, 1), (1, 1, 2), (2, 2, 3), (2, 0, 3), (3, 0, 4), (3, 3, 4), (6, 1, 4)]
print("free MST         :", kruskal(5, E)[0])           # 1 + 1 + 2 + 3
print("forcing edge 6   :", kruskal(5, E, forced=6)[0]) # the weight-6 edge is in no MST
print("banning edge 0   :", kruskal(5, E, banned=0)[0]) # edge 0 is critical -> heavier
print("banning edge 2   :", kruskal(5, E, banned=2)[0]) # edge 2 ties -> same weight
assert kruskal(5, E)[0] == 7
assert kruskal(5, E, forced=6)[0] == 10
assert kruskal(5, E, banned=0)[0] == 8
assert kruskal(5, E, banned=2)[0] == 7
assert kruskal(2, [])[0] is None                        # disconnected -> None, not 0
```

Second-best MST needs one more primitive: **the heaviest edge on the tree path between two
vertices**, which is binary lifting with an aggregate (Pattern 7 §7).

## 4. Worked example — LC 1489 *Find Critical and Pseudo-Critical Edges in MST*

**a. Problem.** An undirected weighted connected graph with `n` vertices and
`edges[i] = [a, b, weight]`. An edge is **critical** if deleting it increases the MST weight (or
disconnects the graph). An edge is **pseudo-critical** if it appears in *some* MST but not all.
Return `[critical, pseudo_critical]` as lists of edge indices. Constraints: `2 <= n <= 100`,
`1 <= edges.length <= min(200, n(n-1)/2)`, all `[a_i, b_i]` pairs distinct.

**Thought process — what actually goes through your head, in order:**

1. *Two definitions, and they are almost the same sentence.* "Critical" = in **every** MST;
   "pseudo-critical" = in **some** MST but not every one. So I really need two predicates per
   edge, and the second is only meaningful relative to the first. Before anything else I check
   the constraints: `E ≤ 200`, `V ≤ 100`. That is tiny. `E` runs of Kruskal is `200 × 200 log 200`
   ≈ 3·10⁵ — nothing. **The constraints have told me a per-edge recomputation is allowed**, which
   changes what "clever" means here.
2. *First idea: enumerate all MSTs and intersect / union them.* The number of MSTs can be
   exponential (a complete graph with all equal weights has `n^(n-2)` spanning trees, all
   minimum). **Killed immediately**, but it clarifies the definitions: "critical" = in the
   intersection, "pseudo-critical" = in the union minus the intersection. That is exactly what I
   will verify against later on tiny inputs.
3. *Second idea, from the definitions directly:*
   - `e` is critical ⟺ the MST **without** `e` is heavier, or does not exist;
   - `e` is in some MST ⟺ the MST **forced** to include `e` weighs the same as the free MST.
   Both are one Kruskal run each. That is `2E` Kruskal runs, well inside budget.
4. *Do I trust "forcing" is legitimate?* This is where I slow down, because "add it first, then
   run Kruskal" is not obviously optimal. The justification is the cut property: contracting `e`
   yields a graph whose MST plus `e` is the minimum spanning tree among all spanning trees
   containing `e`. So `kruskal(forced=e)` really is the cheapest tree containing `e`, and
   comparing it to the free MST weight is exactly the "in some MST" test.
5. *Order of the tests matters.* An edge that is critical also passes the "forced weight equals
   base" test (it is in every MST, so certainly in some). So I must test critical **first** and
   only classify the survivors as pseudo-critical. Getting this order wrong puts every critical
   edge in both lists. The cue: **two overlapping predicates → decide the order before writing
   the `if`.**
6. *Cheaper alternative I note but do not write here:* Tarjan's bridge algorithm on the
   "equal-weight groups" of Kruskal identifies critical edges in one pass — process edges in
   weight groups, and within a group the critical ones are the bridges of the graph formed by
   that group's edges over the current DSU components. That is the `O(E α + E log E)` solution
   and it is the right answer if `E` were 10⁵. At `E = 200` it is showing off.

**b. Brute force.** Enumerate all `C(E, n-1)` edge subsets, keep the spanning trees, find the
minimum weight, then intersect and union the minimum ones. **Time O(C(E, V-1) · V)** —
astronomically bad for real inputs, and exactly the oracle to check against for `V ≤ 6`.

**c. The key observation.** Two single-Kruskal tests characterise both classes:
`weight(banned = e) > base` (or disconnected) ⟺ critical; `weight(forced = e) == base` ⟺ in some
MST. Both follow from the cut/cycle properties.

**d. Derivation.** Compute `base = kruskal(n, edges)`. For each `i`: if
`kruskal(banned=i)` is `None` or `> base`, mark critical; **else** if `kruskal(forced=i) == base`,
mark pseudo-critical.

**e. Dry run** on `n = 5`,
`edges = [[0,1,1],[1,2,1],[2,3,2],[0,3,2],[0,4,3],[3,4,3],[1,4,6]]` (indices 0..6), expected
`[[0,1],[2,3,4,5]]`. Base MST weight = 1+1+2+3 = **7**.

| i | weight | banned weight | critical? | forced weight | pseudo? |
|---|---|---|---|---|---|
| 0 | (0,1,1) | 8 > 7 | **yes** | — | — |
| 1 | (1,2,1) | 8 > 7 | **yes** | — | — |
| 2 | (2,3,2) | 7 | no | 7 | **yes** |
| 3 | (0,3,2) | 7 | no | 7 | **yes** |
| 4 | (0,4,3) | 7 | no | 7 | **yes** |
| 5 | (3,4,3) | 7 | no | 7 | **yes** |
| 6 | (1,4,6) | 7 | no | 10 ≠ 7 | no |

Answer `[[0,1],[2,3,4,5]]` ✓. Edges 2 and 3 tie at weight 2 and are interchangeable, which is
why neither is critical but both are pseudo-critical — the tie is the whole point of the
problem.

**f. Code.**

```python
class DSU:
    def __init__(self, n):
        self.p = list(range(n)); self.r = [0]*n; self.count = n
    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]; x = self.p[x]
        return x
    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b: return False
        if self.r[a] < self.r[b]: a, b = b, a
        self.p[b] = a
        if self.r[a] == self.r[b]: self.r[a] += 1
        self.count -= 1
        return True


def kruskal(n, edges, forced=None, banned=None):
    d = DSU(n); total = 0; used = set()
    if forced is not None:
        w, u, v = edges[forced]
        d.union(u, v); total += w; used.add(forced)
    for i in sorted(range(len(edges)), key=lambda i: edges[i][0]):
        if i == forced or i == banned:
            continue
        w, u, v = edges[i]
        if d.union(u, v):
            total += w; used.add(i)
    return (total, used) if d.count == 1 else (None, None)


def findCriticalAndPseudoCriticalEdges(n, edges_in):
    """LC 1489."""
    edges = [(w, u, v) for u, v, w in edges_in]
    base = kruskal(n, edges)[0]
    crit, pseudo = [], []
    for i in range(len(edges)):
        w_no = kruskal(n, edges, banned=i)[0]
        if w_no is None or w_no > base:                  # critical FIRST
            crit.append(i)
        elif kruskal(n, edges, forced=i)[0] == base:     # then "in some MST"
            pseudo.append(i)
    return [crit, pseudo]


assert findCriticalAndPseudoCriticalEdges(
    5, [[0,1,1],[1,2,1],[2,3,2],[0,3,2],[0,4,3],[3,4,3],[1,4,6]]) == [[0,1],[2,3,4,5]]
assert findCriticalAndPseudoCriticalEdges(4, [[0,1,1],[1,2,1],[2,3,1],[0,3,1]]) == [[],[0,1,2,3]]

from itertools import combinations
import random

def brute_spanning_trees(n, edges):
    out = []
    for comb in combinations(range(len(edges)), n - 1):
        d = DSU(n); ok = True
        for i in comb:
            w, u, v = edges[i]
            if not d.union(u, v):
                ok = False; break
        if ok and d.count == 1:
            out.append((sum(edges[i][0] for i in comb), frozenset(comb)))
    return out

random.seed(87)
tested = 0
for _ in range(500):
    n = random.randint(2, 6)
    pool = [(u, v) for u in range(n) for v in range(u+1, n)]
    random.shuffle(pool)
    m = random.randint(n-1, min(len(pool), 8))
    E = [[u, v, random.randint(1, 6)] for u, v in pool[:m]]
    edges = [(w, u, v) for u, v, w in E]
    trees = brute_spanning_trees(n, edges)
    if not trees:
        continue
    best = min(w for w, _ in trees)
    in_some = {i for w, s in trees if w == best for i in s}
    in_all  = {i for i in range(m) if all(i in s for w, s in trees if w == best)}
    crit, pseudo = findCriticalAndPseudoCriticalEdges(n, E)
    assert set(crit) == in_all, (n, E, crit, in_all)
    assert set(pseudo) == in_some - in_all, (n, E, pseudo, in_some - in_all)
    tested += 1
print(f"LC 1489: critical == 'in EVERY MST' and pseudo == 'in SOME but not every MST',")
print(f"verified against full spanning-tree enumeration on {tested} random graphs")
```

**g. Complexity.** **Time O(E² log E)** — `2E + 1` Kruskal runs, each `O(E log E)` for the sort
plus `O(E α(V))` for the DSU. At `E = 200` that is ≈ `200 · 200 · 8 = 3·10^5` operations.
**Space O(E + V)**. (Sorting the indices once outside the loop drops it to `O(E² α)`.)

## 5. Correctness / invariant proof

**Cut property.** Let `S` be a vertex set and `e` the lightest edge crossing `(S, V\S)`. Let `T`
be an MST not containing `e = (u,v)`. Adding `e` to `T` creates a cycle, which must cross the cut
an even number of times, so it contains another crossing edge `f` with `w(f) >= w(e)`. Then
`T − f + e` is a spanning tree of weight `<= w(T)`, so it is also minimum, and it contains `e`. ∎
(If `w(f) > w(e)` strictly for every alternative, `T` was not minimum — hence "strictly lightest
⇒ in every MST".)

**Cycle property.** Let `C` be a cycle and `e` its unique heaviest edge. If some MST `T` contained
`e`, removing `e` splits `T` into two components, and some other edge `f` of `C` reconnects them
with `w(f) < w(e)`; then `T − e + f` is lighter. Contradiction. ∎

**Critical test.** `e` is in every MST ⟺ deleting `e` raises the MST weight or disconnects.
*(⇐)* If deleting raises the weight, no MST of `G` avoids `e`. *(⇒)* If some MST avoids `e`,
deleting `e` leaves that tree intact and the weight unchanged. ∎

**"In some MST" test via forcing.** `kruskal(forced=e)` returns the minimum weight over spanning
trees containing `e`: contracting `e` and running Kruskal on the contracted graph produces a
minimum spanning tree of the contraction (Kruskal's correctness), and adding `e` back gives the
minimum among trees containing `e` (the cut property is unaffected by the contraction). So `e`
is in some MST of `G` ⟺ that minimum equals the free MST weight. ∎

**Second-best MST.** Let `T` be an MST of weight `W` and `T'` a minimum-weight spanning tree with
`T' ≠ T` (as an edge set). Claim: `T'` differs from `T` by exactly one swap.
*Proof.* Among all spanning trees different from `T`, take one of minimum weight, and among those
one sharing the most edges with `T`. Let `e ∈ T' \ T`. Adding `e` to `T` creates a cycle `C`; let
`f` be the heaviest edge of `C ∩ T`. Then `T − f + e` is a spanning tree, different from `T`, of
weight `W + w(e) − w(f)`. Conversely, for any `T' ≠ T`, pick `e ∈ T' \ T`; the cycle argument
shows `w(T') >= W + w(e) − maxEdgeOnPath_T(u,v)`. Minimising the right-hand side over all
`e ∉ T` therefore gives exactly the second-best weight. ∎

The `maxEdgeOnPath` is the heaviest edge on the `T`-path between `e`'s endpoints, computed by
binary lifting in `O(log V)` per query (Pattern 7 §7).

```python
class DSU:
    def __init__(self, n):
        self.p = list(range(n)); self.r = [0]*n; self.count = n
    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]; x = self.p[x]
        return x
    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b: return False
        if self.r[a] < self.r[b]: a, b = b, a
        self.p[b] = a
        if self.r[a] == self.r[b]: self.r[a] += 1
        self.count -= 1
        return True


def kruskal(n, edges, forced=None, banned=None):
    d = DSU(n); total = 0; used = set()
    if forced is not None:
        w, u, v = edges[forced]
        d.union(u, v); total += w; used.add(forced)
    for i in sorted(range(len(edges)), key=lambda i: edges[i][0]):
        if i == forced or i == banned: continue
        w, u, v = edges[i]
        if d.union(u, v):
            total += w; used.add(i)
    return (total, used) if d.count == 1 else (None, None)


class MaxEdgeLCA:
    def __init__(self, n, tree_adj, root=0):
        LOG = max(1, n.bit_length())
        par = [-1]*n; mx = [0]*n; depth = [0]*n
        seen = [False]*n; seen[root] = True; st = [root]
        while st:
            v = st.pop()
            for w, wt in tree_adj[v]:
                if not seen[w]:
                    seen[w] = True; par[w] = v; mx[w] = wt
                    depth[w] = depth[v] + 1; st.append(w)
        up  = [par] + [[-1]*n for _ in range(LOG - 1)]
        mxs = [mx]  + [[0]*n  for _ in range(LOG - 1)]
        for k in range(1, LOG):
            for v in range(n):
                m = up[k-1][v]
                if m != -1:
                    up[k][v] = up[k-1][m]
                    mxs[k][v] = max(mxs[k-1][v], mxs[k-1][m])
        self.up, self.mxs, self.depth, self.LOG = up, mxs, depth, LOG
    def max_on_path(self, u, v):
        best = 0
        if self.depth[u] < self.depth[v]: u, v = v, u
        d = self.depth[u] - self.depth[v]; k = 0
        while d:
            if d & 1:
                best = max(best, self.mxs[k][u]); u = self.up[k][u]
            d >>= 1; k += 1
        if u == v: return best
        for k in range(self.LOG - 1, -1, -1):
            if self.up[k][u] != self.up[k][v]:
                best = max(best, self.mxs[k][u], self.mxs[k][v])
                u = self.up[k][u]; v = self.up[k][v]
        return max(best, self.mxs[0][u], self.mxs[0][v])


def second_best_mst(n, edges):
    """Minimum weight of a spanning tree whose EDGE SET differs from the MST's."""
    W, used = kruskal(n, edges)
    if W is None:
        return None
    tree_adj = [[] for _ in range(n)]
    for i in used:
        w, u, v = edges[i]
        tree_adj[u].append((v, w)); tree_adj[v].append((u, w))
    M = MaxEdgeLCA(n, tree_adj, 0)
    best = None
    for i, (w, u, v) in enumerate(edges):
        if i in used or u == v:
            continue
        cand = W + w - M.max_on_path(u, v)        # add e, drop the heaviest edge on its cycle
        best = cand if best is None else min(best, cand)
    return best


from itertools import combinations
import random

def brute_second_best(n, edges):
    trees = []
    for comb in combinations(range(len(edges)), n - 1):
        d = DSU(n); ok = True
        for i in comb:
            w, u, v = edges[i]
            if not d.union(u, v):
                ok = False; break
        if ok and d.count == 1:
            trees.append((sum(edges[i][0] for i in comb), frozenset(comb)))
    if not trees:
        return None
    trees.sort()
    best_set = trees[0][1]
    for w, s in trees:
        if s != best_set:
            return w
    return None


random.seed(81)
tested = 0
for _ in range(1500):
    n = random.randint(2, 6)
    pool = [(u, v) for u in range(n) for v in range(u+1, n)]
    random.shuffle(pool)
    m = random.randint(n-1, min(len(pool), 9))
    edges = [(random.randint(1, 9), u, v) for u, v in pool[:m]]
    if kruskal(n, edges)[0] is None:
        continue
    assert second_best_mst(n, edges) == brute_second_best(n, edges), (n, edges)
    tested += 1
print(f"second-best MST == enumeration of ALL spanning trees, {tested} random graphs")

# forced-edge MST against the same oracle
random.seed(83)
tested = 0
for _ in range(600):
    n = random.randint(2, 6)
    pool = [(u, v) for u in range(n) for v in range(u+1, n)]
    random.shuffle(pool)
    m = random.randint(n-1, min(len(pool), 8))
    edges = [(random.randint(1, 9), u, v) for u, v in pool[:m]]
    trees = []
    for comb in combinations(range(m), n - 1):
        d = DSU(n); ok = True
        for i in comb:
            w, u, v = edges[i]
            if not d.union(u, v): ok = False; break
        if ok and d.count == 1:
            trees.append((sum(edges[i][0] for i in comb), frozenset(comb)))
    if not trees:
        continue
    for f in range(m):
        want = min((w for w, s in trees if f in s), default=None)
        assert kruskal(n, edges, forced=f)[0] == want, (n, edges, f)
    tested += 1
print(f"forced-edge Kruskal == cheapest spanning tree containing that edge, {tested} graphs")
```

## 6. Common mistakes, with counterexamples

**M1 — classifying pseudo-critical before critical.** A critical edge also satisfies
"forced weight == base", so testing in the wrong order puts it in both lists.

```python
class DSU:
    def __init__(self, n):
        self.p = list(range(n)); self.r = [0]*n; self.count = n
    def find(self, x):
        while self.p[x] != x: self.p[x] = self.p[self.p[x]]; x = self.p[x]
        return x
    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b: return False
        if self.r[a] < self.r[b]: a, b = b, a
        self.p[b] = a
        if self.r[a] == self.r[b]: self.r[a] += 1
        self.count -= 1
        return True

def kruskal(n, edges, forced=None, banned=None):
    d = DSU(n); total = 0
    if forced is not None:
        w, u, v = edges[forced]; d.union(u, v); total += w
    for i in sorted(range(len(edges)), key=lambda i: edges[i][0]):
        if i == forced or i == banned: continue
        w, u, v = edges[i]
        if d.union(u, v): total += w
    return total if d.count == 1 else None

def classify(n, edges_in, pseudo_first):
    edges = [(w, u, v) for u, v, w in edges_in]
    base = kruskal(n, edges)
    crit, pseudo = [], []
    for i in range(len(edges)):
        if pseudo_first:
            if kruskal(n, edges, forced=i) == base:      # BUG: this is true for critical too
                pseudo.append(i)
            else:
                w_no = kruskal(n, edges, banned=i)
                if w_no is None or w_no > base: crit.append(i)
        else:
            w_no = kruskal(n, edges, banned=i)
            if w_no is None or w_no > base: crit.append(i)
            elif kruskal(n, edges, forced=i) == base: pseudo.append(i)
    return [crit, pseudo]

E = [[0,1,1],[1,2,1],[2,3,2],[0,3,2],[0,4,3],[3,4,3],[1,4,6]]
print("correct order :", classify(5, E, False))
print("pseudo first  :", classify(5, E, True))
assert classify(5, E, False) == [[0,1],[2,3,4,5]]
assert classify(5, E, True) == [[],[0,1,2,3,4,5]]        # WRONG: 0 and 1 land in pseudo
```

Edges 0 and 1 are critical. Testing "pseudo" first files them as pseudo-critical and leaves the
critical list **empty**.

**M2 — treating "disconnects" as different from "increases the weight".** If banning `e`
disconnects the graph, `e` is critical. Returning `None` and then comparing `None > base` raises
a `TypeError` in Python 3 — which is at least loud. Comparing `float('inf')` silently works.
Handle the case explicitly.

**M3 — second-best MST computed as "the MST after deleting each MST edge, minimised".** That is a
*different* quantity (it forbids the deleted edge instead of merely swapping it out) and it is
also `O(V · E log E)` instead of `O(E log V)`. It happens to give the same number here — but the
formulation via `maxEdgeOnPath` is the one that generalises and the one you can prove.

**M4 — assuming the second-best MST is strictly heavier.** With ties it can have the **same**
weight and a different edge set. Decide which definition the problem wants; the exchange formula
`W + w(e) − maxEdgeOnPath` gives the "different edge set" version. For "strictly greater weight"
you must track the largest **and second-largest** distinct edge weights on the path.

**M5 — using an MST path as a shortest path.** `n = 3`, edges `(0,1,1)`, `(1,2,1)`, `(0,2,1.9)`:
the MST is `{(0,1),(1,2)}` and the MST path from 0 to 2 costs 2, while the direct edge costs 1.9.
MST minimises the **total**, not any pairwise distance. (It *does* minimise the maximum edge on
the path — that is the minimax/bottleneck property, and it is what LC 1631 and LC 778 use.)

## 7. Interview variations

- **Boruvka**, when the edges are implicit:

```python
class DSU:
    def __init__(self, n):
        self.p = list(range(n)); self.r = [0]*n; self.count = n
    def find(self, x):
        while self.p[x] != x: self.p[x] = self.p[self.p[x]]; x = self.p[x]
        return x
    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b: return False
        if self.r[a] < self.r[b]: a, b = b, a
        self.p[b] = a
        if self.r[a] == self.r[b]: self.r[a] += 1
        self.count -= 1
        return True

def kruskal_weight(n, edges):
    d = DSU(n); total = 0
    for w, u, v in sorted(edges):
        if d.union(u, v): total += w
    return total if d.count == 1 else None

def boruvka(n, edges):
    """Every component picks its own cheapest outgoing edge, all at once. O(E log V)."""
    d = DSU(n); total = 0
    while d.count > 1:
        cheapest = [-1]*n                       # per component: index of its lightest out-edge
        for i, (w, u, v) in enumerate(edges):
            a, b = d.find(u), d.find(v)
            if a == b:
                continue
            for c in (a, b):
                if cheapest[c] == -1 or (w, i) < (edges[cheapest[c]][0], cheapest[c]):
                    cheapest[c] = i
        progress = False
        for c in range(n):
            i = cheapest[c]
            if i != -1:
                w, u, v = edges[i]
                if d.union(u, v):
                    total += w; progress = True
        if not progress:
            return None                         # disconnected
    return total

import random
random.seed(89)
for _ in range(800):
    n = random.randint(1, 7)
    pool = [(u, v) for u in range(n) for v in range(u+1, n)]
    random.shuffle(pool)
    edges = [(random.randint(1, 9), u, v) for u, v in pool[:random.randint(0, len(pool))]]
    assert boruvka(n, edges) == kruskal_weight(n, edges), (n, edges)
print("Boruvka == Kruskal on 800 random graphs")
```

  The tie-break `(w, i)` matters: with equal weights, an arbitrary choice can make two
  components each select the *other* end of the same edge and form a cycle. Breaking ties by a
  total order (weight, then index) makes the chosen edge set acyclic. That is the classic
  Boruvka bug and it is one line.

- **Minimax path / bottleneck** (LC 1631 *Path With Minimum Effort*, LC 778 *Swim in Rising
  Water*): the answer is the maximum edge on the MST path, so Kruskal-until-connected or
  Dijkstra-with-`max` both work. Kruskal's version: sort edges, union until `s` and `t` are in
  the same component; the last weight added is the answer.
- **LC 1697 Checking Existence of Edge Length Limited Paths** — sort queries by limit and edges
  by weight, sweep with a DSU: an offline technique that is the natural partner to this pattern.
- **MST under vertex additions** (LC 1584 *Min Cost to Connect All Points*) — dense Prim in
  `O(n²)` beats Kruskal's `O(n² log n)` when the graph is complete.
- **Minimum spanning arborescence** (directed MST) — Chu–Liu/Edmonds, `O(VE)`. Name it; do not
  attempt it under time pressure.
- **Steiner tree** (connect a *subset* of terminals) — NP-hard in general; DP over subsets in
  `O(3^k · V + 2^k · V log V)` for `k` terminals.

## 8. Practice problems — NO solutions

**Entry ticket**
- 1584. Min Cost to Connect All Points
- 1135. Connecting Cities With Minimum Cost
- 1319. Number of Operations to Make Network Connected

**Core**
- 1489. Find Critical and Pseudo-Critical Edges in Minimum Spanning Tree
- 1631. Path With Minimum Effort
- 778. Swim in Rising Water
- 1697. Checking Existence of Edge Length Limited Paths

**Stretch**
- 1579. Remove Max Number of Edges to Keep Graph Fully Traversable
- 2685. Count the Number of Complete Components
- Codeforces 1108F. MST Unification
- SPOJ MST / "second minimum spanning tree" problems
- Codeforces 888G. Xor-MST (Boruvka + a binary trie — the reason Boruvka exists)

---

# Pattern 12 — Graph modelling: seeing a graph that is not there

## 1. Intuition, no code

This is the pattern that decides interviews, and it is the least algorithmic thing in the file.
Every technique above assumes you already have a graph. Most hard problems do not give you one.

The move is always the same:

> **Vertices = the distinct situations you can be in. Edges = the legal single moves between
> them. Then "minimum number of operations" is BFS, "minimum total cost" is Dijkstra, "is it
> reachable" is DFS, and "how many ways" is a DP over the state DAG.**

The reason this is hard is that a "situation" is rarely a thing the problem names. It might be:

| the problem talks about | the vertex is |
|---|---|
| a 4-wheel combination lock | the 4-digit string, 10 000 of them |
| a 2×3 sliding puzzle | the board as a 6-character permutation, 720 of them |
| bus routes and stops | **the route**, not the stop |
| a maze with keys and doors | `(cell, bitmask of keys held)` |
| dividing `a/b` given ratios | the *variable*, with edge weights being ratios |
| jugs of water | `(litres in jug A, litres in jug B)` |
| a string being transformed | the string itself |
| a number reachable by ×2 and −1 | the number |

Two heuristics for finding the vertex set:

1. **Ask what you would have to write down to pause the process and resume it later.** That is
   the state. Anything you would *not* need to write down is not part of it — and leaving it out
   is what keeps the state space small.
2. **Count the states before you write any code.** If the count is ≤ ~10⁶ you can BFS it. If it is
   10¹⁵, you have the wrong state, or the problem is not a search.

And one modelling trick that comes up constantly: **when a group of items are all mutually
connected, do not add the `k²` edges — add one virtual vertex and `k` edges through it.** A bus
route joining 500 stops is 500 edges through a route-vertex, not 124 750 stop-to-stop edges.

## 2. Recognition — how to spot it

The tell-tale phrases:

- "**minimum number of** moves / operations / steps / turns / transformations";
- "**can you reach** X from Y" with a fixed, small set of legal moves;
- "each move you may do one of the following: …" followed by a short list;
- "the **shortest sequence** of …";
- anything with a small configuration described exactly (a lock, a board, a set of held items).

And the structural tells:

- the set of reachable configurations is **finite and countable**;
- moves are **reversible or not** — it does not matter, but it decides directed vs undirected;
- all moves cost the same → BFS; costs differ → Dijkstra; costs are 0/1 → deque (Pattern 8).

**Looks applicable but is not:**

- *"Minimum number of operations"* where the operations are on **numbers with unbounded range**
  (e.g. LC 991 *Broken Calculator*: double or subtract 1, target up to 10⁹). The state space is
  unbounded, so BFS is not the answer — reverse the operations and be greedy. The cue that BFS
  is wrong is precisely "I cannot bound the number of states".
- *"Count the ways"* where the state graph has cycles — that is infinite, not a DP. Check
  acyclicity first (Pattern 4/10).
- *"Minimum operations to transform string A into string B"* with **insert/delete/replace** —
  that is edit distance, a DP; the "graph" has `|A|·|B|` states and the BFS framing costs you
  nothing but also gains nothing. Use DP when the state has a natural product structure and
  every edge goes "forward"; use BFS when moves can go backwards too.
- *"Shortest path in a weighted graph you were given"* — you already have the graph; this pattern
  is about the ones you do not.

## 3. Minimal template, derived from the invariant

**Invariant.** BFS explores states in non-decreasing distance from the start; a state is enqueued
at most once, with its final (minimum) distance.

The template is the same four decisions every time:

1. **Encode the state as something hashable and canonical.** A tuple, a string, an int. Canonical
   matters: two encodings of the same situation must be equal, or `seen` fails to prune. (A board
   as a string, a key set as a bitmask, a lock as `"0000"`.)
2. **Write `moves(state)` as a generator.** Keep it separate from the search — that is where all
   the problem-specific logic lives, and it is the only part that changes between problems.
3. **`seen` on push, not on pop.** Marking on pop lets a state be enqueued many times before it is
   processed; that is a memory blow-up, not a correctness bug, but it is the difference between
   passing and MLE.
4. **Track distance by layers** (`for _ in range(len(q))`) or by storing it in the queue tuple.
   Layers are cheaper and read better when the answer is "how many steps".

```python
from collections import deque

def bfs_states(start, is_goal, moves):
    """Generic state-space BFS. Returns the minimum number of moves, or -1."""
    if is_goal(start):
        return 0
    seen = {start}                        # rule 3: mark on PUSH
    q = deque([start])
    d = 0
    while q:
        d += 1
        for _ in range(len(q)):           # rule 4: one whole layer
            s = q.popleft()
            for t in moves(s):            # rule 2: all problem logic lives here
                if t in seen:
                    continue
                if is_goal(t):
                    return d
                seen.add(t)
                q.append(t)
    return -1


# Demo 1: LC 752 Open the Lock, expressed through the generic driver
def openLock(deadends, target):
    dead = set(deadends)
    if "0000" in dead:
        return -1
    def moves(s):
        for i in range(4):
            for delta in (1, -1):
                t = s[:i] + str((int(s[i]) + delta) % 10) + s[i+1:]
                if t not in dead:
                    yield t
    return bfs_states("0000", lambda s: s == target, moves)

assert openLock(["0201","0101","0102","1212","2002"], "0202") == 6
assert openLock(["8888"], "0009") == 1
assert openLock(["8887","8889","8878","8898","8788","8988","7888","9888"], "8888") == -1
assert openLock(["0000"], "8888") == -1


# Demo 2: LC 773 Sliding Puzzle, same driver, different moves()
def slidingPuzzle(board):
    start = "".join(str(x) for row in board for x in row)
    nbr = {0: (1, 3), 1: (0, 2, 4), 2: (1, 5), 3: (0, 4), 4: (1, 3, 5), 5: (2, 4)}
    def moves(s):
        z = s.index('0')
        for j in nbr[z]:
            l = list(s); l[z], l[j] = l[j], l[z]
            yield "".join(l)
    return bfs_states(start, lambda s: s == "123450", moves)

assert slidingPuzzle([[1,2,3],[4,0,5]]) == 1
assert slidingPuzzle([[1,2,3],[5,4,0]]) == -1
assert slidingPuzzle([[4,1,2],[5,0,3]]) == 5


# Demo 3: LC 864 Shortest Path to Get All Keys - the state is (cell, keys)
def shortestPathAllKeys(grid):
    m, n = len(grid), len(grid[0])
    start = None; all_keys = 0
    for r in range(m):
        for c in range(n):
            ch = grid[r][c]
            if ch == '@':
                start = (r, c, 0)
            elif ch.islower():
                all_keys |= 1 << (ord(ch) - 97)
    def moves(s):
        r, c, k = s
        for dr, dc in ((0,1),(0,-1),(1,0),(-1,0)):
            nr, nc = r + dr, c + dc
            if not (0 <= nr < m and 0 <= nc < n):
                continue
            ch = grid[nr][nc]
            if ch == '#':
                continue
            nk = k
            if ch.islower():
                nk |= 1 << (ord(ch) - 97)
            elif ch.isupper() and not (k >> (ord(ch) - 65)) & 1:
                continue                                   # locked door, no key
            yield (nr, nc, nk)
    return bfs_states(start, lambda s: s[2] == all_keys, moves)

assert shortestPathAllKeys(["@.a..","###.#","b.A.B"]) == 8
assert shortestPathAllKeys(["@..aA","..B#.","....b"]) == 6
assert shortestPathAllKeys(["@Aa"]) == -1
print("one 15-line BFS driver, three completely different problems: LC 752, 773, 864")
```

That the same driver solves a combination lock, a sliding puzzle and a key-collecting maze is the
whole point of this pattern. **The algorithm is never the hard part; `moves()` is.**

## 4. Worked example — LC 815 *Bus Routes*

**a. Problem.** `routes[i]` is the (cyclic) list of stops served by bus `i`. You start at stop
`source` and want to reach stop `target`. Return the **least number of buses** you must take, or
`-1`. Constraints: `1 <= routes.length <= 500`, `1 <= sum(routes[i].length) <= 10^5`,
`0 <= routes[i][j] < 10^6`.

**Thought process — what actually goes through your head, in order:**

1. *"Least number of buses" — a shortest path. On what graph?* My first instinct is the obvious
   one: vertices are **stops**, and two stops are adjacent if some route serves both. Then the
   answer is… the number of *stops* on the path, which is **not** what is asked. Already a
   mismatch: the thing being counted (buses) is not the thing I made a vertex (stops).
2. *First idea anyway: stops as vertices, and count route changes.* Two problems. (a) Building
   the edges is quadratic: a route with 10⁵ stops contributes `10^5 choose 2 ≈ 5·10^9` edges —
   **killed by the constraints** on its own. (b) Even with the edges, "number of buses" is not
   the path length; I would need to track which bus I am on, i.e. a state `(stop, bus)`, and now
   I have both problems at once.
3. *Second idea: fix (a) with a virtual vertex.* A clique of `k` stops becomes `k` edges through
   one "route vertex". That is the standard trick and it works. But look at what it produces:
   a bipartite graph of stops and routes, where a path alternates stop, route, stop, route… and
   the number of **route** vertices on the path is exactly the number of buses taken. So the
   quantity I want is "how many route-vertices did I pass".
4. *Third idea, and the simplification:* if the answer only counts route vertices, drop the stop
   vertices from the search entirely. **Make the routes the vertices.** Two routes are adjacent
   iff they share a stop. Start from every route serving `source` (that is 1 bus), and BFS; the
   answer is the layer at which some route serves `target`. The graph now has ≤ 500 vertices —
   from 10⁵ down to 500, and the thing I am counting is the thing I am traversing. The cue:
   **"count the groups, not the members" → make the group the vertex.**
5. *Now the cost of building "two routes share a stop".* Naively `O(R² · k)`. Better: build
   `stop → [routes]` once (`O(Σ|routes|)`), then during the BFS, when I pop a route I walk its
   stops and enqueue every unseen route through those stops. To keep it linear I mark **stops**
   as seen too, so each stop's route list is expanded at most once. Total `O(Σ|routes|)`.
6. *Edge cases I write down before coding:* `source == target` → 0 buses (no bus needed); either
   stop not served by any route → `-1`.

**b. Brute force.** Build the stop-to-stop graph explicitly and BFS over `(stop, current bus)`.
**Time O((Σ|routes|)²)** to build the edges — `10^10` at the limits; **space** the same. Dead.

**c. The key observation.** The answer counts **routes**, so routes should be the vertices.
Adjacency ("these two routes share a stop") never needs to be materialised: expanding a route's
stop list through the `stop → routes` index gives the neighbours on demand, and marking stops as
seen bounds the total expansion work by `Σ|routes|`.

**d. Derivation.** Build `stop_to_routes`. Seed the queue with every route serving `source`, at
distance 1. Pop a route, scan its stops; if any is `target`, return the distance; otherwise, for
each unseen stop, enqueue its unseen routes at distance + 1.

**e. Dry run** on `routes = [[1,2,7],[3,6,7]]`, `source = 1`, `target = 6` (answer 2).

| step | queue | seen routes | seen stops | action |
|---|---|---|---|---|
| 0 | `[(0, 1)]` | `{0}` | `{1}` | route 0 serves stop 1 → seed at distance 1 |
| 1 | `[]` | `{0}` | `{1}` | pop `(0,1)`: stops of route 0 are 1, 2, 7 — none is 6 |
| 2 | `[(1, 2)]` | `{0,1}` | `{1,2,7}` | stop 7 also belongs to route 1 → enqueue at distance 2 |
| 3 | `[]` | | | pop `(1,2)`: stops of route 1 are 3, 6, 7 — **6 is the target** → return **2** |

Two buses: route 0 from stop 1 to stop 7, then route 1 from stop 7 to stop 6. Note the search
never considered a single stop-to-stop edge.

**f. Code.**

```python
from collections import deque, defaultdict

def numBusesToDestination(routes, source, target):
    """LC 815 — the vertices are ROUTES, not stops."""
    if source == target:
        return 0
    stop_to_routes = defaultdict(list)
    for i, r in enumerate(routes):
        for s in r:
            stop_to_routes[s].append(i)
    if source not in stop_to_routes or target not in stop_to_routes:
        return -1
    seen_route = set(); seen_stop = {source}
    q = deque()
    for i in stop_to_routes[source]:
        seen_route.add(i); q.append((i, 1))
    while q:
        r, d = q.popleft()
        for s in routes[r]:
            if s == target:
                return d
            if s in seen_stop:                  # each stop is expanded at most once
                continue
            seen_stop.add(s)
            for r2 in stop_to_routes[s]:
                if r2 not in seen_route:
                    seen_route.add(r2); q.append((r2, d + 1))
    return -1


assert numBusesToDestination([[1,2,7],[3,6,7]], 1, 6) == 2
assert numBusesToDestination([[7,12],[4,5,15],[6],[15,19],[9,12,13]], 15, 12) == -1
assert numBusesToDestination([[1,2,7],[3,6,7]], 1, 1) == 0
assert numBusesToDestination([[1,7],[3,5]], 5, 5) == 0
assert numBusesToDestination([[1,7]], 1, 7) == 1

# cross-check against an explicit (stop, buses-taken) BFS on small random inputs
import random
def brute_buses(routes, source, target):
    if source == target:
        return 0
    best = {}
    q = deque([(source, 0)])
    best[source] = 0
    while q:
        stop, d = q.popleft()
        for i, r in enumerate(routes):
            if stop in r:
                for s2 in r:
                    if s2 not in best or best[s2] > d + 1:
                        best[s2] = d + 1
                        q.append((s2, d + 1))
    return best.get(target, -1) if target in best else -1

random.seed(91)
for _ in range(3000):
    R = random.randint(1, 4)
    routes = [random.sample(range(8), random.randint(1, 4)) for _ in range(R)]
    src, tgt = random.randrange(8), random.randrange(8)
    a = numBusesToDestination([r[:] for r in routes], src, tgt)
    b = brute_buses([r[:] for r in routes], src, tgt)
    assert a == b, (routes, src, tgt, a, b)
print("LC 815 route-BFS == stop-level BFS on 3000 random inputs, plus the samples")
```

**g. Complexity.** **Time Θ(Σ|routes[i]|)** — the index is built in one pass; in the BFS every
route is popped at most once and its stop list scanned once, and every stop's route list is
expanded at most once thanks to `seen_stop`. **Space Θ(Σ|routes[i]|)** for the index plus O(R)
for the queue. Compare with the stop-graph brute force's `Θ((Σ|routes|)²)`.

## 5. Correctness / invariant proof

**BFS invariant.** States are dequeued in non-decreasing distance, and a state is enqueued
exactly once (marked on push). *Proof:* the queue is FIFO and every push has distance
`d(current) + 1`, so the queue's contents are non-decreasing and span at most two values; a
state pushed once is never pushed again because it is in `seen`. Hence the distance recorded is
the minimum. ∎

**The model is faithful (LC 815).** A sequence of buses `r₁, …, r_k` taking you from `source` to
`target` exists **iff** `r₁` serves `source`, consecutive routes share a stop, and `r_k` serves
`target` — which is precisely a path of length `k` in the route graph starting at a
source-serving route. So minimising `k` in the original problem is minimising path length in the
route graph. ∎

**The `seen_stop` pruning is safe.** If a stop `s` was expanded at distance `d`, every route
through `s` was enqueued at `d + 1`, which is the minimum possible for those routes given that
they can be reached via `s`. Reaching `s` again later means `d' >= d`, and any route through `s`
already has a value `<= d + 1 <= d' + 1`. So nothing is lost. ∎

**Cost.** Every route is dequeued at most once (`seen_route`), and its stop list is scanned once,
giving `Σ|routes|`. Every stop is expanded at most once (`seen_stop`), and its route list has
total size `Σ|routes|`. ∎

## 6. Common mistakes, with counterexamples

**M1 — marking `seen` on pop instead of push.**

```python
from collections import deque

def bfs_push(start, goal, moves):
    if start == goal: return 0
    seen = {start}; q = deque([start]); d = 0; pushes = 1
    while q:
        d += 1
        for _ in range(len(q)):
            s = q.popleft()
            for t in moves(s):
                if t in seen: continue
                if t == goal: return d, pushes
                seen.add(t); q.append(t); pushes += 1
    return -1, pushes

def bfs_pop(start, goal, moves):
    """BUG: a state can be enqueued many times before it is ever popped."""
    if start == goal: return 0
    seen = set(); q = deque([start]); d = 0; pushes = 1
    while q:
        d += 1
        for _ in range(len(q)):
            s = q.popleft()
            if s in seen: continue
            seen.add(s)
            for t in moves(s):
                if t == goal: return d, pushes
                if t not in seen:
                    q.append(t); pushes += 1
    return -1, pushes

# a 6x6 grid of states, every cell connected to its 4 neighbours
N = 6
def moves(s):
    r, c = s
    for dr, dc in ((0,1),(0,-1),(1,0),(-1,0)):
        nr, nc = r+dr, c+dc
        if 0 <= nr < N and 0 <= nc < N:
            yield (nr, nc)

a = bfs_push((0,0), (N-1,N-1), moves)
b = bfs_pop((0,0), (N-1,N-1), moves)
print("mark on push:", a, "   mark on pop:", b)
assert a[0] == b[0] == 2*(N-1)          # same distance...
assert b[1] > a[1]                      # ...but many more enqueues
print(f"same answer, {b[1]}/{a[1]} = {b[1]/a[1]:.1f}x the pushes -- that ratio is your memory")
```

Both give the right distance; the pop-marking version enqueues each state once per incoming
edge. On a grid that is a constant factor; on a state graph with high out-degree (a 4-wheel lock
has 8, a sliding puzzle up to 4, a `(node, mask)` product can have dozens) it is the difference
between passing and MLE.

**M2 — a non-canonical state encoding.** If the same situation can be written two ways (a set as
a sorted list *and* as an unsorted list, a board as a tuple-of-tuples *and* as a string), `seen`
stops pruning and the search explodes. Normalise inside `moves()`.

**M3 — modelling the member instead of the group.** The LC 815 stop-graph model is `10^10` edges
(§4b). Whenever a problem has "everything in this group is mutually connected", count the edges
before writing them.

**M4 — BFS on an unbounded state space.** LC 991 *Broken Calculator*: from `x` you may double or
subtract 1, reaching `y ≤ 10^9`. Forward BFS is unbounded (doubling forever). Reversing the
operations (`y` halves when even, else `y+1`) makes it a greedy `O(log y)` walk. The diagnostic:
**if you cannot state an upper bound on the number of reachable states, BFS is the wrong tool.**

**M5 — forgetting the trivial answer.** `source == target` → 0 in LC 815; `target == "0000"` → 0
in LC 752 (unless `"0000"` is a deadend, in which case still 0 — read carefully). These are
one-line guards and they are what the sample tests are for.

## 7. Interview variations — five more disguises

**(1) LC 399 Evaluate Division — a graph where "distance" is a product.**
Variables are vertices; `a / b = 2.0` is an edge `a → b` of weight 2 and `b → a` of weight 0.5.
A query `a / c` is a path, and the answer is the **product** of the weights. Everything about
BFS/DFS transfers because multiplication of positive reals is as associative as addition.

```python
from collections import defaultdict, deque

def calcEquation(equations, values, queries):
    g = defaultdict(dict)
    for (a, b), v in zip(equations, values):
        g[a][b] = v; g[b][a] = 1.0 / v
    out = []
    for a, b in queries:
        if a not in g or b not in g:
            out.append(-1.0); continue
        if a == b:
            out.append(1.0); continue
        q = deque([(a, 1.0)]); seen = {a}; got = -1.0
        while q:
            x, prod = q.popleft()
            if x == b:
                got = prod; break
            for y, w in g[x].items():
                if y not in seen:
                    seen.add(y); q.append((y, prod * w))
        out.append(got)
    return out

r = calcEquation([["a","b"],["b","c"]], [2.0, 3.0],
                 [["a","c"],["b","a"],["a","e"],["a","a"],["x","x"]])
assert [round(x, 5) for x in r] == [6.0, 0.5, -1.0, 1.0, -1.0], r
print("LC 399 ok — the edge weight is a ratio, the path value is a product")
```

**(2) LC 127 Word Ladder — words are vertices, "differ in one letter" is the edge.** Building the
edges pairwise is `O(N² · L)`; the trick is the **wildcard virtual vertex**: `"hit"` connects to
the patterns `"*it"`, `"h*t"`, `"hi*"`, and two words are adjacent iff they share a pattern. That
is `O(N · L)` edges instead of `O(N²)` — the same "virtual vertex for a clique" move as LC 815.

**(3) LC 365 Water and Jug Problem — the state is `(litres in A, litres in B)`.** Six moves: fill
either jug, empty either jug, pour A→B, pour B→A. At most `(x+1)·(y+1)` states. (There is also a
one-line number-theory answer — `z <= x + y` and `z % gcd(x, y) == 0` — which is the better
solution and a good reminder that BFS is a *fallback*, not always the point.)

**(4) LC 2101 Detonate the Maximum Bombs — "bomb `i` can trigger bomb `j`" is a directed edge.**
The geometry (does `j` lie inside `i`'s radius?) is not a graph question at all; once you have
written the `n²` reachability edges, the answer is "the largest reachable set from any start",
which is `n` DFS runs, or SCC + condensation for a cleaner `O(V+E)`. The modelling insight is
that **the relation is directed and not symmetric** — a big bomb triggers a small one but not
vice versa — which is exactly the mistake people make.

**(5) "Minimum operations to transform X into Y"** in its purest form: LC 2059 *Minimum
Operations to Convert Number* (`x + nums[i]`, `x - nums[i]`, `x XOR nums[i]`, values bounded to
`[0, 1000]`). The bound on the value range is what makes the state space finite — **the
constraint that looks like flavour text is the one that licenses BFS.** Read the bounds first;
they tell you whether a state graph exists.

A sixth, worth naming because it is the same idea one level up: **LC 787 and LC 1293 are this
pattern too.** `(node, stops used)` and `(cell, eliminations left)` are state products; Pattern 8
is a special case of Pattern 12 where the extra dimension happens to be a budget.

## 8. Practice problems — NO solutions

**Entry ticket**
- 127. Word Ladder
- 752. Open the Lock
- 399. Evaluate Division

**Core**
- 815. Bus Routes
- 773. Sliding Puzzle
- 864. Shortest Path to Get All Keys
- 2059. Minimum Operations to Convert Number
- 1293. Shortest Path in a Grid with Obstacles Elimination

**Stretch**
- 847. Shortest Path Visiting All Nodes (state = `(node, visited mask)`)
- 1345. Jump Game IV (virtual vertex per value)
- 2290. Minimum Obstacle Removal to Reach Corner
- 1970. Last Day Where You Can Still Cross
- 2612. Minimum Reverse Operations
- 913. Cat and Mouse (state = `(mouse, cat, turn)`, plus game-theoretic BFS)

---

# End of file

## Pattern-to-signal summary table

| # | Pattern | The signal in the statement | The move | Cost |
|---|---|---|---|---|
| 0 | DFS timestamps | anything about ancestors, subtrees, cycles | stamp `tin`/`tout`, derive `low` | Θ(V+E) |
| 1 | Bridges | "critical connection", edge removal disconnects | `low[v] > tin[u]` | Θ(V+E) |
| 2 | Articulation / BCC | "critical router", vertex removal disconnects | `low[v] >= tin[u]`, root has ≥2 children | Θ(V+E) |
| 3 | SCC | directed + mutual reachability | Tarjan (1 pass) or Kosaraju (2 passes) | Θ(V+E) |
| 4 | Condensation DAG | directed + cycles + optimisation over walks | condense, then topological DP | Θ(V+E) |
| 5 | Functional graph | `edges[i]` is a single int | rho decomposition with timestamps | Θ(V) |
| 6 | Euler / Hierholzer | "use every edge/ticket exactly once" | degree check, then retire-on-stuck | Θ(V+E) |
| 7 | Binary lifting | "kth ancestor", "LCA", many queries | `up[k][v] = up[k-1][up[k-1][v]]` | Θ(V log V) / Θ(log V) |
| 8 | 0-1 BFS | every weight is 0 or 1 | deque: 0 → front, 1 → back | Θ(V+E) |
| 8 | Dijkstra with state | "at most k stops / removals / fuel" | state = `(node, budget)` | O(E·K·log(V·K)) |
| 9 | Max flow / min cut | "minimum to separate", "maximum pairs" | Dinic; min cut = residual reachability | O(V²E), O(E√V) unit |
| 9 | König | "minimum X covering every Y", bipartite | min vertex cover = max matching | O(V·E) |
| 10 | Topological DP | DAG + longest / count / shortest | fuse the DP into Kahn's queue | Θ(V+E) |
| 11 | MST extras | "in every / some MST", "second best" | ban / force / swap with `maxEdgeOnPath` | O(E log E) |
| 12 | Graph modelling | "minimum operations", a small configuration | state = vertex, move = edge, BFS | Θ(states + moves) |

## The five mistakes most likely to cost points

1. **Recursion.** A 10⁵-node path is a legal input to LC 1192, to every SCC problem and to
   LC 1483. `RecursionError` at the default limit of 1000; `sys.setrecursionlimit` trades a clean
   exception for a segfault. Write the `(vertex, child_index)` iterative stack (Part 0 §5) once
   and reuse it everywhere.
2. **`>` versus `>=` in the low-link test, and forgetting the root.** Bridges are strict
   (`low[v] > tin[u]`), articulation points are not (`low[v] >= tin[u]`), and the DFS root has a
   *different rule entirely* (≥ 2 tree children). All three mistakes produce wrong answers on
   three-vertex graphs — verified in Patterns 1 and 2.
3. **A per-node `visited` on a budgeted shortest path.** LC 787: plain Dijkstra returns 100 where
   the answer is 6, and it fails on only ~0.1% of random inputs, so testing will not save you.
   When a constraint limits how a path may be built, the constraint belongs in the state.
4. **Missing the residual reverse edge in max flow.** Without `cap[e ^ 1] += f` the algorithm is
   a greedy path-packer and returns 1 where the answer is 2 on a five-edge network. The reverse
   edge is not a pipe; it is permission to change your mind.
5. **Marking `seen` on pop instead of push in a state-space BFS**, and building `k²` edges for a
   group of `k` mutually-connected items. Both are correct and both are the reason a solution
   times out or runs out of memory: LC 815's stop graph has 10¹⁰ edges, the route graph has 500
   vertices.

Runner-up, because it costs *silent* points rather than a wrong answer: **skipping the parent by
vertex instead of by edge id.** It is invisible on LeetCode (no duplicate edges guaranteed) and
wrong the first time a multigraph appears.

## Links to related files

| File | What it has that this file assumes or extends |
|---|---|
| **00** — problem-solving framework | the seven-step protocol; "state the invariant before the code" is the discipline every derivation here follows |
| **01** — complexity & Python costs | why `deque` beats `list.pop(0)`, why a `set` of tuples costs what it does, measured heap costs |
| **16** — recursion & divide and conquer | the recursion contract; the recursive→iterative conversion table in Part 0 §5 is its graph-shaped instance |
| **18** — trees | rooted-tree traversal, tree DP; Pattern 7 is its "many queries" extension |
| **20–22** — graphs (BFS, DFS, topological sort, Dijkstra, Bellman–Ford, Floyd–Warshall, union-find, Kruskal, Prim) | **everything this file builds on.** Patterns 8, 10, 11 extend them directly |
| **24** — DP advanced | bitmask DP (the alternative to matching in LC 1349), interval DP, tree DP; "DP is a DAG in disguise" is Pattern 10 |
| **26** — bit manipulation | key-set masks in Pattern 12, submask enumeration in LC 1349 |
| **28** — Fenwick / segment tree / sparse table | the sparse table used for O(1) LCA in Pattern 7; Euler-tour flattening makes subtree queries into range queries |
| **15** — matrix / grid | grid-as-graph, 0-1 BFS on grids, multi-source BFS — Pattern 8 and Pattern 12 in their two-dimensional form |
| **31** — competitive-programming tactics | I/O speed, when to reach for these algorithms under contest time pressure |
