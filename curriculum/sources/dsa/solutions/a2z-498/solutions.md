# Kosaraju's algorithm: solutions

[Kosaraju's algorithm (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/kosaraju's-algorithm?category=additional-algorithms&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Mutual reachability from per-vertex searches.

**Complexity.** Time O(V · (V + E)), space O(V²) [Certain].

```python
class Solution:
    def kosaraju(self, V: int, edges: List[List[int]]) -> int:
        adj = [[] for _ in range(V)]
        for a, b in edges:
            adj[a].append(b)
        reach = []
        for s in range(V):
            seen, stack = {s}, [s]
            while stack:
                u = stack.pop()
                for v in adj[u]:
                    if v not in seen:
                        seen.add(v)
                        stack.append(v)
            reach.append(seen)
        comp, count = [-1] * V, 0
        for u in range(V):
            if comp[u] < 0:
                for v in range(V):
                    if v in reach[u] and u in reach[v]:
                        comp[v] = count
                count += 1
        return count
```

## Approach 1: Kosaraju (two passes)
**Idea.** Finish order, then the reversed graph. Taught on Day 40.

**Why it works.** Taking vertices in decreasing finish time visits components in a topological order of the condensation, and in the reversed graph no edge leaves the current component toward an unvisited one [Certain].

**Complexity.** Time O(V + E), space O(V + E) [Certain].

```python
class Solution:
    def kosaraju(self, V: int, edges: List[List[int]]) -> int:
        adj = [[] for _ in range(V)]
        radj = [[] for _ in range(V)]
        for a, b in edges:
            adj[a].append(b)
            radj[b].append(a)
        seen, order = [False] * V, []
        for s in range(V):
            if seen[s]:
                continue
            seen[s] = True
            stack = [(s, 0)]
            while stack:
                u, i = stack[-1]
                if i == len(adj[u]):
                    order.append(u)
                    stack.pop()
                    continue
                stack[-1] = (u, i + 1)
                v = adj[u][i]
                if not seen[v]:
                    seen[v] = True
                    stack.append((v, 0))
        done, count = [False] * V, 0
        for s in reversed(order):
            if done[s]:
                continue
            count += 1
            done[s] = True
            stack = [s]
            while stack:
                u = stack.pop()
                for v in radj[u]:
                    if not done[v]:
                        done[v] = True
                        stack.append(v)
        return count
```

## Approach 2: Tarjan (one pass with low-links)
**Idea.** Discovery index, low-link and an explicit stack. Taught on Day 40.

**Why it works.** low[u] is the smallest index reachable from u's subtree through at most one back edge to a vertex still on the stack; u roots an SCC exactly when low[u] = index[u], and the stack above u is that SCC [Certain].

**Complexity.** Time O(V + E), space O(V) [Certain].

```python
class Solution:
    def kosaraju(self, V: int, edges: List[List[int]]) -> int:
        adj = [[] for _ in range(V)]
        for a, b in edges:
            adj[a].append(b)
        idx, low, on = [-1] * V, [0] * V, [False] * V
        st, t, count = [], 0, 0
        for s in range(V):
            if idx[s] != -1:
                continue
            idx[s] = low[s] = t
            t += 1
            st.append(s)
            on[s] = True
            work = [(s, 0)]
            while work:
                u, i = work[-1]
                if i < len(adj[u]):
                    work[-1] = (u, i + 1)
                    v = adj[u][i]
                    if idx[v] == -1:
                        idx[v] = low[v] = t
                        t += 1
                        st.append(v)
                        on[v] = True
                        work.append((v, 0))
                    elif on[v]:
                        low[u] = min(low[u], idx[v])
                else:
                    work.pop()
                    if work:
                        p = work[-1][0]
                        low[p] = min(low[p], low[u])
                    if low[u] == idx[u]:
                        count += 1
                        while True:
                            w = st.pop()
                            on[w] = False
                            if w == u:
                                break
        return count
```

## Interview choice
Approach 1 is what this item asks for; Approach 2 if asked for one pass [Likely].
