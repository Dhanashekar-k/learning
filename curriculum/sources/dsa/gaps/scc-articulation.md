# Coverage lesson: strongly connected components and articulation points

*New (Dec 2026). Covers Striver A2Z step 15, "Additional algorithms": Kosaraju's algorithm and articulation points. Bridges are in today's lesson card; this uses the same discovery times and low links. Attempt each "Before you read" box first.*

## 1. Strongly connected components (Kosaraju)

A strongly connected component (SCC) of a directed graph is a maximal set of nodes in which every node can reach every other. Collapsing each SCC to one node leaves a DAG (the condensation), which is why SCCs show up whenever a directed graph has cycles and you want to reason about it like a DAG: 2-SAT, "which nodes can reach everything", dependency cycles.

> **Before you read.** Run a DFS on the graph and record each node's finishing time. The node that finishes last lies in an SCC with no incoming edges from other SCCs (a source of the condensation). If you now explore the **reversed** graph from that node, why can you not leave its SCC?

**Kosaraju:**

1. DFS the graph; push each node onto a list when it finishes.
2. Reverse every edge.
3. Take nodes in decreasing finishing time; each one not yet visited starts a DFS in the reversed graph, and everything that DFS reaches is one SCC.

**Why it works.** The last-finishing node u lies in a source SCC C of the condensation. In the reversed graph, C becomes a sink: no edges leave C towards components that are not yet assigned. So the DFS from u collects exactly C. Remove C and repeat: the next unvisited node in decreasing finishing order lies in a source of what remains.

```python
def kosaraju(n, edges):                   # nodes 0..n-1, edges (u, v) directed
    g = [[] for _ in range(n)]
    rg = [[] for _ in range(n)]
    for u, v in edges:
        g[u].append(v); rg[v].append(u)
    order, seen = [], [False] * n
    for s in range(n):                    # pass 1: iterative DFS, record finishing order
        if seen[s]:
            continue
        seen[s] = True
        st = [(s, 0)]
        while st:
            u, i = st.pop()
            if i < len(g[u]):
                st.append((u, i + 1))
                v = g[u][i]
                if not seen[v]:
                    seen[v] = True
                    st.append((v, 0))
            else:
                order.append(u)
    comp, c = [-1] * n, 0
    for s in reversed(order):             # pass 2: reversed graph, decreasing finish time
        if comp[s] != -1:
            continue
        comp[s] = c
        st = [s]
        while st:
            u = st.pop()
            for v in rg[u]:
                if comp[v] == -1:
                    comp[v] = c
                    st.append(v)
        c += 1
    return c, comp                        # number of SCCs, component of each node
```

O(V + E) time and space. Iterative DFS matters in Python: a recursive one exceeds the recursion limit on a few thousand nodes. Tarjan's algorithm finds SCCs in one pass with low links; it is worth knowing it exists, but Kosaraju is easier to get right under pressure.

## 2. Articulation points

An articulation point (cut vertex) of an undirected graph is a node whose removal increases the number of connected components.

> **Before you read.** In a DFS tree, give every node its discovery time `tin` and `low` = the smallest `tin` reachable from its subtree using tree edges down and at most one back edge. For a non-root node u with a child v, what does `low[v] >= tin[u]` say about v's subtree?

It says that v's subtree has no back edge to anything above u, so every path from that subtree to the rest of the graph goes through u: removing u cuts it off. So:

- a **non-root** u is an articulation point if some child v has `low[v] >= tin[u]`;
- the **root** is one if it has two or more DFS children (they cannot reach each other except through it).

Compare bridges: an edge (u, v) to a child is a bridge when `low[v] > tin[u]` (strict). The difference is that a back edge from v's subtree to u itself saves the edge but not the vertex.

```python
def articulation_points(n, edges):        # undirected, nodes 0..n-1
    g = [[] for _ in range(n)]
    for u, v in edges:
        g[u].append(v); g[v].append(u)
    tin, low = [-1] * n, [0] * n
    cut, timer = set(), 0
    for root in range(n):
        if tin[root] != -1:
            continue
        tin[root] = low[root] = timer; timer += 1
        children = 0
        st = [(root, -1, 0)]              # (node, parent, next neighbour index)
        while st:
            u, p, i = st.pop()
            if i < len(g[u]):
                st.append((u, p, i + 1))
                v = g[u][i]
                if v == p:
                    continue
                if tin[v] == -1:
                    tin[v] = low[v] = timer; timer += 1
                    if u == root:
                        children += 1
                    st.append((v, u, 0))
                else:
                    low[u] = min(low[u], tin[v])          # back edge
            elif p != -1:                                 # u is finished: report to its parent
                low[p] = min(low[p], low[u])
                if p != root and low[u] >= tin[p]:
                    cut.add(p)
        if children >= 2:
            cut.add(root)
    return sorted(cut)
```

O(V + E). Skipping the parent by node (`v == p`) is wrong when there are parallel edges between u and p; with multigraphs, skip by edge id instead.

## Traps

- In Kosaraju, taking the second pass in increasing finishing order, or on the original graph instead of the reversed one: components merge.
- In articulation points, using `>` (the bridge condition) instead of `>=`, or applying the child rule to the root.
- Updating `low[u]` from a back edge with `low[v]` instead of `tin[v]`: it can report wrong articulation points. Use `tin[v]` for back edges.

## Practice

Today's Striver A2Z bank (Kosaraju's algorithm, articulation points). After today's LeetCode 1192 (critical connections), say in one sentence how the bridge condition differs from the articulation-point condition.
