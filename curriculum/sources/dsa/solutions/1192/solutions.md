# 1192. Critical Connections in a Network: solutions

[LeetCode 1192](https://leetcode.com/problems/critical-connections-in-a-network/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Edges may be returned in any order and orientation; the checker sorts them.

## Brute force
**Idea.** Remove each edge and test connectivity.

**Complexity.** Time O(E · (n + E)), space O(n + E) [Certain].

```python
from collections import deque

class Solution:
    def criticalConnections(self, n: int, connections: List[List[int]]) -> List[List[int]]:
        out = []
        for skip in range(len(connections)):
            adj = [[] for _ in range(n)]
            for i, (a, b) in enumerate(connections):
                if i != skip:
                    adj[a].append(b)
                    adj[b].append(a)
            seen = [False] * n
            seen[0] = True
            q = deque([0])
            while q:
                x = q.popleft()
                for y in adj[x]:
                    if not seen[y]:
                        seen[y] = True
                        q.append(y)
            if not all(seen):
                out.append(connections[skip])
        return out
```

## Approach 1: Iterative Tarjan bridges
**Idea.** Discovery times and low-links with an explicit stack. Taught on Day 40.

**Why it works.** In an undirected DFS every non-tree edge joins a vertex to an ancestor. A tree edge (u, v) lies on a cycle exactly when some vertex in v's subtree has a back edge to u or above, i.e. low[v] ≤ disc[u]; otherwise removing it cuts v's subtree off [Certain]. Skipping the parent by edge id (not vertex) keeps parallel edges correct.

**Complexity.** Time O(n + E), space O(n + E) [Certain].

```python
class Solution:
    def criticalConnections(self, n: int, connections: List[List[int]]) -> List[List[int]]:
        adj = [[] for _ in range(n)]
        for i, (a, b) in enumerate(connections):
            adj[a].append((b, i))
            adj[b].append((a, i))
        disc = [-1] * n
        low = [0] * n
        out = []
        timer = 0
        disc[0] = low[0] = 0
        stack = [(0, -1, 0)]                 # vertex, parent edge id, next neighbour index
        while stack:
            u, pe, k = stack[-1]
            if k < len(adj[u]):
                stack[-1] = (u, pe, k + 1)
                v, eid = adj[u][k]
                if eid == pe:
                    continue
                if disc[v] == -1:
                    timer += 1
                    disc[v] = low[v] = timer
                    stack.append((v, eid, 0))
                elif disc[v] < low[u]:
                    low[u] = disc[v]
            else:
                stack.pop()
                if stack:
                    p = stack[-1][0]
                    if low[u] < low[p]:
                        low[p] = low[u]
                    if low[u] > disc[p]:
                        out.append([p, u])
        return out
```

## Approach 2: Recursive Tarjan with a raised limit
**Idea.** The textbook recursive form.

**Why it works.** Same invariant as Approach 1 [Certain]. Depth can reach n = 10^5; plain Python recursion handled that depth on CPython 3.14 in an earlier measurement, but it depends on the platform's stack [Likely].

**Complexity.** Time O(n + E), space O(n + E) [Certain].

```python
import sys

class Solution:
    def criticalConnections(self, n: int, connections: List[List[int]]) -> List[List[int]]:
        sys.setrecursionlimit(300000)
        adj = [[] for _ in range(n)]
        for i, (a, b) in enumerate(connections):
            adj[a].append((b, i))
            adj[b].append((a, i))
        disc = [-1] * n
        low = [0] * n
        out = []
        timer = [0]

        def dfs(u, pe):
            disc[u] = low[u] = timer[0]
            timer[0] += 1
            for v, eid in adj[u]:
                if eid == pe:
                    continue
                if disc[v] == -1:
                    dfs(v, eid)
                    low[u] = min(low[u], low[v])
                    if low[v] > disc[u]:
                        out.append([u, v])
                else:
                    low[u] = min(low[u], disc[v])

        dfs(0, -1)
        return out
```

## Interview choice
Approach 2 to explain, Approach 1 when depth matters [Likely].
