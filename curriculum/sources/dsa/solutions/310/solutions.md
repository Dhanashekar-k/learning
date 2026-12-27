# 310. Minimum Height Trees: solutions

[LeetCode 310](https://leetcode.com/problems/minimum-height-trees/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Roots may come in any order; the checker sorts them.

## Brute force
**Idea.** BFS from each node.

**Complexity.** Time O(n²), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def findMinHeightTrees(self, n: int, edges: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)

        def height(s):
            dist = [-1] * n
            dist[s] = 0
            q = deque([s])
            while q:
                u = q.popleft()
                for v in adj[u]:
                    if dist[v] < 0:
                        dist[v] = dist[u] + 1
                        q.append(v)
            return max(dist)

        h = [height(s) for s in range(n)]
        m = min(h)
        return [s for s in range(n) if h[s] == m]
```

## Approach 1: Peel leaves layer by layer
**Idea.** Topological trimming toward the centre. Taught on Day 24.

**Why it works.** Every remaining node's farthest node is a current leaf, so removing all leaves lowers each eccentricity by 1 and keeps the minimisers; at most two nodes remain at the end, and they are the centre [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def findMinHeightTrees(self, n: int, edges: List[List[int]]) -> List[int]:
        if n <= 2:
            return list(range(n))
        adj = [set() for _ in range(n)]
        for a, b in edges:
            adj[a].add(b)
            adj[b].add(a)
        leaves = [u for u in range(n) if len(adj[u]) == 1]
        left = n
        while left > 2:
            left -= len(leaves)
            nxt = []
            for u in leaves:
                v = adj[u].pop()
                adj[v].discard(u)
                if len(adj[v]) == 1:
                    nxt.append(v)
            leaves = nxt
        return leaves
```

## Approach 2: Middle of a diameter
**Idea.** Two BFS passes find a longest path; its middle one or two nodes are the answer. BFS is taught on Day 23.

**Why it works.** A BFS from any node ends at an endpoint of some diameter, and a second BFS from there finds the diameter; the tree's centre is the middle of any diameter [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def findMinHeightTrees(self, n: int, edges: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)

        def bfs(s):
            par = [-2] * n
            par[s] = -1
            q, last = deque([s]), s
            while q:
                u = q.popleft()
                last = u
                for v in adj[u]:
                    if par[v] == -2:
                        par[v] = u
                        q.append(v)
            return last, par

        a, _ = bfs(0)
        b, par = bfs(a)
        path = [b]
        while par[path[-1]] != -1:
            path.append(par[path[-1]])
        k = len(path)
        return sorted({path[(k - 1) // 2], path[k // 2]})
```

## Interview choice
Approach 1 [Likely]; Approach 2 is a good follow-up.
