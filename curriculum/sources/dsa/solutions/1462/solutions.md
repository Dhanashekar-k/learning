# 1462. Course Schedule IV: solutions

[LeetCode 1462](https://leetcode.com/problems/course-schedule-iv/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** One BFS per query.

**Complexity.** Time O(Q · (n + E)), space O(n + E) [Certain].

```python
from collections import deque

class Solution:
    def checkIfPrerequisite(self, numCourses: int, prerequisites: List[List[int]], queries: List[List[int]]) -> List[bool]:
        adj = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            adj[a].append(b)
        out = []
        for u, v in queries:
            seen, q, found = {u}, deque([u]), False
            while q and not found:
                x = q.popleft()
                for y in adj[x]:
                    if y == v:
                        found = True
                        break
                    if y not in seen:
                        seen.add(y)
                        q.append(y)
            out.append(found)
        return out
```

## Approach 1: Boolean Floyd-Warshall
**Idea.** Transitive closure over all intermediates. Taught on Day 39.

**Why it works.** The same induction as Floyd-Warshall, with "path exists" in place of "shortest length" [Certain].

**Complexity.** Time O(n^3 + Q), space O(n^2) [Certain].

```python
class Solution:
    def checkIfPrerequisite(self, numCourses: int, prerequisites: List[List[int]], queries: List[List[int]]) -> List[bool]:
        n = numCourses
        reach = [[False] * n for _ in range(n)]
        for a, b in prerequisites:
            reach[a][b] = True
        for k in range(n):
            rk = reach[k]
            for i in range(n):
                if reach[i][k]:
                    ri = reach[i]
                    for j in range(n):
                        if rk[j]:
                            ri[j] = True
        return [reach[u][v] for u, v in queries]
```

## Approach 2: Topological order with bitset ancestor sets
**Idea.** Process courses in topological order; each course's set of prerequisites is the union over its direct prerequisites of (their set plus themselves), stored as an integer bitmask. Topological sort is taught on Day 24, bit tricks on Day 36.

**Why it works.** Every direct prerequisite is processed before the course, so its set is complete when merged [Certain].

**Complexity.** Time O(E · n / 64 + n + Q) word operations, space O(n^2) bits [Certain].

```python
from collections import deque

class Solution:
    def checkIfPrerequisite(self, numCourses: int, prerequisites: List[List[int]], queries: List[List[int]]) -> List[bool]:
        n = numCourses
        adj = [[] for _ in range(n)]
        indeg = [0] * n
        for a, b in prerequisites:
            adj[a].append(b)
            indeg[b] += 1
        anc = [0] * n
        q = deque(i for i in range(n) if indeg[i] == 0)
        while q:
            a = q.popleft()
            for b in adj[a]:
                anc[b] |= anc[a] | (1 << a)
                indeg[b] -= 1
                if indeg[b] == 0:
                    q.append(b)
        return [bool(anc[v] >> u & 1) for u, v in queries]
```

## Interview choice
Approach 1 [Likely]: three nested loops and n ≤ 100.
