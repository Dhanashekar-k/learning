# 684. Redundant Connection: solutions

[LeetCode 684](https://leetcode.com/problems/redundant-connection/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try removing each edge from the last; return the first whose removal leaves a connected graph.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def findRedundantConnection(self, edges: List[List[int]]) -> List[int]:
        n = len(edges)
        for skip in range(n - 1, -1, -1):
            adj = [[] for _ in range(n + 1)]
            for i, (a, b) in enumerate(edges):
                if i != skip:
                    adj[a].append(b)
                    adj[b].append(a)
            seen, stack = {1}, [1]
            while stack:
                x = stack.pop()
                for y in adj[x]:
                    if y not in seen:
                        seen.add(y)
                        stack.append(y)
            if len(seen) == n:
                return edges[skip]
        return []
```

## Approach 1: Union-find, first edge inside one component
**Idea.** Add edges in order; the first edge joining two already-connected vertices is the answer. Taught on Day 25.

**Why it works.** The graph has exactly one cycle. Before its last edge (in input order) arrives, the other cycle edges have connected its endpoints, so `find` agrees there; no earlier edge can agree, because before the cycle is complete the processed edges form a forest. Removing that edge breaks the only cycle and leaves a tree, and it is the latest such edge [Certain].

**Complexity.** Time O(n·α(n)), space O(n) [Certain].

```python
class Solution:
    def findRedundantConnection(self, edges: List[List[int]]) -> List[int]:
        parent = list(range(len(edges) + 1))
        size = [1] * (len(edges) + 1)

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra == rb:
                return [a, b]
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            size[ra] += size[rb]
        return []
```

## Approach 2: DFS reachability before each edge
**Idea.** Build the graph incrementally; before adding edge (a, b), check with a DFS whether a already reaches b.

**Why it works.** Same argument as Approach 1, with DFS replacing `find` [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def findRedundantConnection(self, edges: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(len(edges) + 1)]
        for a, b in edges:
            seen, stack = {a}, [a]
            while stack:
                x = stack.pop()
                if x == b:
                    return [a, b]
                for y in adj[x]:
                    if y not in seen:
                        seen.add(y)
                        stack.append(y)
            adj[a].append(b)
            adj[b].append(a)
        return []
```

## Interview choice
Approach 1 [Likely]; explain why the first "already connected" edge is also the last cycle edge in input order.
