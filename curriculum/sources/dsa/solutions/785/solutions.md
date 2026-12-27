# 785. Is Graph Bipartite?: solutions

[LeetCode 785](https://leetcode.com/problems/is-graph-bipartite/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every 2-colouring, checked against every edge.

**Complexity.** Time O(2^n · (n + E)), space O(n) [Certain].

```python
class Solution:
    def isBipartite(self, graph: List[List[int]]) -> bool:
        n = len(graph)
        for mask in range(1 << n):
            if all((mask >> u & 1) != (mask >> v & 1) for u in range(n) for v in graph[u]):
                return True
        return False
```

## Approach 1: BFS 2-colouring
**Idea.** Propagate alternating colours from each uncoloured node. Taught on Day 23.

**Why it works.** In a connected component, fixing one node's colour forces every other node's colour along any path; the BFS assigns exactly those forced colours, so a same-colour edge means no valid colouring exists, and its absence is a valid colouring [Certain].

**Complexity.** Time O(n + E), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def isBipartite(self, graph: List[List[int]]) -> bool:
        color = [-1] * len(graph)
        for s in range(len(graph)):
            if color[s] >= 0:
                continue
            color[s] = 0
            q = deque([s])
            while q:
                u = q.popleft()
                for v in graph[u]:
                    if color[v] < 0:
                        color[v] = color[u] ^ 1
                        q.append(v)
                    elif color[v] == color[u]:
                        return False
        return True
```

## Approach 2: Union-find on neighbourhoods
**Idea.** All neighbours of u must share a side, so union them together; a conflict is u ending in the same set as a neighbour. Taught on Day 25.

**Why it works.** If the graph is bipartite, all neighbours of any u lie on one side, so every set built by the unions stays inside one side and never contains two adjacent nodes: no false alarm. If a component is not bipartite, any two of its nodes are joined by a walk of even length (detour around an odd cycle to fix the parity), and consecutive even-position nodes of that walk share a neighbour, so once every node is processed the whole component is one set. Take the last node w of that component to be processed: its own unions only merge neighbour sets, so for w to end up with its neighbours, w's set must already have been one of its neighbours' sets, and the check catches it [Certain].

**Complexity.** Time O((n + E)·α(n)), space O(n) [Certain].

```python
class Solution:
    def isBipartite(self, graph: List[List[int]]) -> bool:
        parent = list(range(len(graph)))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for u, nbrs in enumerate(graph):
            if not nbrs:
                continue
            first = find(nbrs[0])
            for v in nbrs:
                if find(u) == find(v):
                    return False
                parent[find(v)] = first
        return True
```

## Interview choice
Approach 1 [Likely]; say "loop over every node" before anyone asks about disconnected graphs.
