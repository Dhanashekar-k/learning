# M Coloring Problem: solutions

[M-Coloring Problem (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/m-coloring-problem-1587115620/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** All colour assignments.

**Complexity.** Time O(m^n · E), space O(n) [Certain].

```python
from itertools import product

class Solution:
    def graphColoring(self, n: int, edges: List[List[int]], m: int) -> bool:
        return any(all(col[a] != col[b] for a, b in edges) for col in product(range(m), repeat=n))
```

## Approach 1: Backtracking with neighbour checks
**Idea.** Colour vertices in order, checking coloured neighbours. Taught on Day 20.

**Why it works.** A partial colouring with a conflict cannot be completed, so pruning it loses nothing; every complete proper colouring is reachable as a branch [Certain].

**Complexity.** Time O(m^n) worst case, space O(n + E) [Certain].

```python
class Solution:
    def graphColoring(self, n: int, edges: List[List[int]], m: int) -> bool:
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        col = [-1] * n

        def go(v):
            if v == n:
                return True
            for c in range(m):
                if all(col[u] != c for u in adj[v]):
                    col[v] = c
                    if go(v + 1):
                        return True
                    col[v] = -1
            return False

        return go(0)
```

## Interview choice
Approach 1 [Likely]; say that the problem is NP-complete.
