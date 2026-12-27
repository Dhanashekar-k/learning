# Find the MST weight: solutions

[Find the MST weight (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/find-the-mst-weight?category=minimum-spanning-tree&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** All (V − 1)-edge subsets.

**Complexity.** Time O(C(E, V − 1) · V), space O(V) [Certain].

```python
from itertools import combinations

class Solution:
    def spanningTree(self, V: int, edges: List[List[int]]) -> int:
        best = None
        for sub in combinations(edges, V - 1):
            parent = list(range(V))

            def find(x):
                while parent[x] != x:
                    x = parent[x]
                return x

            ok = True
            for u, v, w in sub:
                a, b = find(u), find(v)
                if a == b:
                    ok = False
                    break
                parent[a] = b
            if ok:
                total = sum(w for _, _, w in sub)
                best = total if best is None else min(best, total)
        return best if best is not None else 0
```

## Approach 1: Kruskal with union-find
**Idea.** Lightest edges first, skip cycles. Taught on Day 40.

**Why it works.** Each accepted edge is the lightest edge crossing the cut between its endpoint's component and the rest, so by the cut property the accepted set extends to an MST [Certain].

**Complexity.** Time O(E log E), space O(V) [Certain].

```python
class Solution:
    def spanningTree(self, V: int, edges: List[List[int]]) -> int:
        parent = list(range(V))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        total = 0
        for u, v, w in sorted(edges, key=lambda e: e[2]):
            a, b = find(u), find(v)
            if a != b:
                parent[a] = b
                total += w
        return total
```

## Approach 2: Prim with a heap
**Idea.** Grow one tree by the lightest edge leaving it. Taught on Day 40.

**Why it works.** The lightest edge from the tree to the outside crosses the cut (tree, rest), so it belongs to some MST [Certain].

**Complexity.** Time O(E log V), space O(V + E) [Certain].

```python
import heapq

class Solution:
    def spanningTree(self, V: int, edges: List[List[int]]) -> int:
        adj = [[] for _ in range(V)]
        for u, v, w in edges:
            adj[u].append((w, v))
            adj[v].append((w, u))
        seen = [False] * V
        heap = [(0, 0)]
        total = 0
        while heap:
            w, u = heapq.heappop(heap)
            if seen[u]:
                continue
            seen[u] = True
            total += w
            for e in adj[u]:
                if not seen[e[1]]:
                    heapq.heappush(heap, e)
        return total
```

## Interview choice
Either; Kruskal is shorter with union-find at hand [Likely].
