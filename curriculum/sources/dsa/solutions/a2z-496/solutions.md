# Articulation point in graph: solutions

[Articulation Point (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/articulation-point2616/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Remove each vertex and recount.

**Complexity.** Time O(V · (V + E)), space O(V + E) [Certain].

```python
class Solution:
    def articulationPoints(self, V: int, edges: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(V)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)

        def comps(skip):
            seen = [False] * V
            if skip >= 0:
                seen[skip] = True
            c = 0
            for s in range(V):
                if not seen[s]:
                    c += 1
                    seen[s] = True
                    stack = [s]
                    while stack:
                        u = stack.pop()
                        for v in adj[u]:
                            if not seen[v]:
                                seen[v] = True
                                stack.append(v)
            return c

        base = comps(-1)
        res = [v for v in range(V) if comps(v) > base]
        return res or [-1]
```

## Approach 1: Tarjan's low-link (iterative)
**Idea.** One DFS with discovery times and low values. Taught on Day 40.

**Why it works.** If every child subtree of u has a back edge above u, removing u leaves them attached; a child with low ≥ tin[u] can only reach the rest through u. The root separates its children exactly when it has two or more [Certain].

**Complexity.** Time O(V + E), space O(V + E) [Certain].

```python
class Solution:
    def articulationPoints(self, V: int, edges: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(V)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        tin, low = [-1] * V, [0] * V
        cut = [False] * V
        t = 0
        for s in range(V):
            if tin[s] != -1:
                continue
            tin[s] = low[s] = t
            t += 1
            children = 0
            work = [(s, -1, 0)]
            while work:
                u, parent, i = work[-1]
                if i < len(adj[u]):
                    work[-1] = (u, parent, i + 1)
                    v = adj[u][i]
                    if v == parent:
                        continue
                    if tin[v] == -1:
                        tin[v] = low[v] = t
                        t += 1
                        if u == s:
                            children += 1
                        work.append((v, u, 0))
                    else:
                        low[u] = min(low[u], tin[v])
                else:
                    work.pop()
                    if work:
                        p = work[-1][0]
                        low[p] = min(low[p], low[u])
                        if p != s and low[u] >= tin[p]:
                            cut[p] = True
            if children > 1:
                cut[s] = True
        res = [v for v in range(V) if cut[v]]
        return res or [-1]
```

## Interview choice
Approach 1 [Likely].
