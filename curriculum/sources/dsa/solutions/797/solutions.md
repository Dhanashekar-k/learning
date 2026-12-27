# 797. All Paths From Source to Target: solutions

[LeetCode 797](https://leetcode.com/problems/all-paths-from-source-to-target/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Paths may be returned in any order; the checker sorts them.

## Brute force
**Idea.** All sequences of distinct nodes from 0 to n − 1, filtered by the edges.

**Complexity.** Time O(n!·n) worst case, space O(n) [Certain].

```python
from itertools import permutations

class Solution:
    def allPathsSourceTarget(self, graph: List[List[int]]) -> List[List[int]]:
        n = len(graph)
        edges = {(u, v) for u in range(n) for v in graph[u]}
        middle = list(range(1, n - 1))
        out = []
        for r in range(len(middle) + 1):
            for mid in permutations(middle, r):
                path = [0, *mid, n - 1]
                if all((a, b) in edges for a, b in zip(path, path[1:])):
                    out.append(path)
        return out
```

## Approach 1: Backtracking DFS
**Idea.** Extend the current path along each outgoing edge. Taught on Days 19 and 24.

**Why it works.** Every path from 0 is a sequence of edges, and the DFS tries every outgoing edge at every step; in a DAG no path repeats a node, so the search ends [Certain].

**Complexity.** Time O(2^n · n), space O(n) besides the output [Certain].

```python
class Solution:
    def allPathsSourceTarget(self, graph: List[List[int]]) -> List[List[int]]:
        target, out, path = len(graph) - 1, [], [0]

        def go(u):
            if u == target:
                out.append(path[:])
                return
            for v in graph[u]:
                path.append(v)
                go(v)
                path.pop()

        go(0)
        return out
```

## Approach 2: Memoised paths from each node
**Idea.** `paths(u)` = `[[u] + p for v in graph[u] for p in paths(v)]`, with `paths(target) = [[target]]`, cached per node. DP on DAGs is taught from Day 29.

**Why it works.** Every path from u starts with an edge u → v followed by a path from v; caching avoids recomputing suffixes shared by many prefixes [Certain].

**Complexity.** Time and space O(2^n · n) for the output, with each node's list built once [Certain].

```python
from functools import lru_cache

class Solution:
    def allPathsSourceTarget(self, graph: List[List[int]]) -> List[List[int]]:
        target = len(graph) - 1

        @lru_cache(maxsize=None)
        def paths(u):
            if u == target:
                return [[target]]
            return [[u] + p for v in graph[u] for p in paths(v)]

        return [list(p) for p in paths(0)]
```

## Interview choice
Approach 1 [Likely]; explain why no visited set is needed in a DAG.
