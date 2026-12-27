# 1489. Find Critical and Pseudo-Critical Edges in Minimum Spanning Tree: solutions

[LeetCode 1489](https://leetcode.com/problems/find-critical-and-pseudo-critical-edges-in-minimum-spanning-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Both lists may be in any order; the checker sorts each.

## Brute force
**Idea.** Enumerate every spanning tree and classify edges by membership in the minimum ones.

**Complexity.** Time O(C(E, n − 1) · n), space O(E) [Certain].

```python
from itertools import combinations

class Solution:
    def findCriticalAndPseudoCriticalEdges(self, n: int, edges: List[List[int]]) -> List[List[int]]:
        def spanning(subset):
            parent = list(range(n))

            def find(x):
                while parent[x] != x:
                    x = parent[x]
                return x

            for i in subset:
                a, b = find(edges[i][0]), find(edges[i][1])
                if a == b:
                    return False
                parent[a] = b
            return True

        trees = [s for s in combinations(range(len(edges)), n - 1) if spanning(s)]
        best = min(sum(edges[i][2] for i in s) for s in trees)
        mins = [set(s) for s in trees if sum(edges[i][2] for i in s) == best]
        critical = [i for i in range(len(edges)) if all(i in s for s in mins)]
        pseudo = [i for i in range(len(edges)) if i not in critical and any(i in s for s in mins)]
        return [critical, pseudo]
```

## Approach 1: Kruskal with one edge excluded or forced
**Idea.** Compare the MST weight with an edge removed, and with an edge forced first. Kruskal is taught on Day 25.

**Why it works.** If every MST contains e, removing e leaves only heavier spanning trees (or none), so the weight rises; conversely, if the weight without e is still W, some MST avoids e. Forcing e first and completing greedily gives the lightest spanning tree containing e (the cut and cycle properties make Kruskal optimal under the constraint), so its weight is W exactly when some MST contains e [Certain].

**Complexity.** Time O(E log E + E^2 · α(n)), space O(n + E) [Certain].

```python
class Solution:
    def findCriticalAndPseudoCriticalEdges(self, n: int, edges: List[List[int]]) -> List[List[int]]:
        order = sorted(range(len(edges)), key=lambda i: edges[i][2])
        INF = float("inf")

        def mst(skip, force):
            parent = list(range(n))

            def find(x):
                while parent[x] != x:
                    parent[x] = parent[parent[x]]
                    x = parent[x]
                return x

            weight, used = 0, 0
            if force is not None:
                u, v, w = edges[force]
                parent[find(u)] = find(v)
                weight, used = w, 1
            for i in order:
                if i == skip or i == force:
                    continue
                u, v, w = edges[i]
                ru, rv = find(u), find(v)
                if ru != rv:
                    parent[ru] = rv
                    weight += w
                    used += 1
            return weight if used == n - 1 else INF

        base = mst(None, None)
        critical, pseudo = [], []
        for i in range(len(edges)):
            if mst(i, None) > base:
                critical.append(i)
            elif mst(None, i) == base:
                pseudo.append(i)
        return [critical, pseudo]
```

## Interview choice
Approach 1 [Likely]; state the exclude / force-include tests before coding.
