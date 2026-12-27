# 2050. Parallel Courses III: solutions

[LeetCode 2050](https://leetcode.com/problems/parallel-courses-iii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Relax "finish after the slowest prerequisite" over all relations until stable.

**Complexity.** Time O(n · E), space O(n) [Certain].

```python
class Solution:
    def minimumTime(self, n: int, relations: List[List[int]], time: List[int]) -> int:
        finish = time[:]
        for _ in range(n):
            changed = False
            for a, b in relations:
                if finish[a - 1] + time[b - 1] > finish[b - 1]:
                    finish[b - 1] = finish[a - 1] + time[b - 1]
                    changed = True
            if not changed:
                break
        return max(finish)
```

## Approach 1: Kahn's topological order with finish times
**Idea.** Longest path through a DAG with node weights. Topological sort is taught on Day 24.

**Why it works.** A course can start once its last prerequisite finishes, so finish[v] = time[v] + max finish over prerequisites; Kahn's algorithm pops v only after all its prerequisites, so their finish times are final [Certain].

**Complexity.** Time O(n + E), space O(n + E) [Certain].

```python
from collections import deque

class Solution:
    def minimumTime(self, n: int, relations: List[List[int]], time: List[int]) -> int:
        adj = [[] for _ in range(n)]
        indeg = [0] * n
        for a, b in relations:
            adj[a - 1].append(b - 1)
            indeg[b - 1] += 1
        start = [0] * n
        finish = [0] * n
        q = deque(i for i in range(n) if indeg[i] == 0)
        while q:
            u = q.popleft()
            finish[u] = start[u] + time[u]
            for v in adj[u]:
                if finish[u] > start[v]:
                    start[v] = finish[u]
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return max(finish)
```

## Approach 2: Memoised DFS over prerequisites
**Idea.** finish(v) = time[v] + max finish over its prerequisites, cached. Memoisation is taught on Day 29.

**Why it works.** The graph is acyclic, so the recursion terminates and each value depends only on v [Certain]. Depth can reach n = 5·10^4, so a dict cache and a raised limit are used (functools.cache adds C frames at that depth) [Likely].

**Complexity.** Time O(n + E), space O(n + E) [Certain].

```python
import sys

class Solution:
    def minimumTime(self, n: int, relations: List[List[int]], time: List[int]) -> int:
        sys.setrecursionlimit(200000)
        pre = [[] for _ in range(n)]
        for a, b in relations:
            pre[b - 1].append(a - 1)
        memo = {}

        def finish(v):
            if v in memo:
                return memo[v]
            best = 0
            for u in pre[v]:
                f = finish(u)
                if f > best:
                    best = f
            memo[v] = best + time[v]
            return memo[v]

        return max(finish(v) for v in range(n))
```

## Interview choice
Approach 1 [Likely]; no recursion depth issues.
