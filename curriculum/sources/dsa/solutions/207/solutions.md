# 207. Course Schedule: solutions

[LeetCode 207](https://leetcode.com/problems/course-schedule/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Remove free courses by repeated full passes until nothing changes.

**Complexity.** Time O(V·(V + E)), space O(V + E) [Certain].

```python
class Solution:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        need = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            need[a].append(b)
        done = [False] * numCourses
        changed = True
        while changed:
            changed = False
            for c in range(numCourses):
                if not done[c] and all(done[b] for b in need[c]):
                    done[c] = changed = True
        return all(done)
```

## Approach 1: Kahn's algorithm
**Idea.** Count unfinished prerequisites; process courses as their count reaches zero. Topological sorting is taught on Day 24.

**Why it works.** A course on a cycle never reaches in-degree 0, because some prerequisite on the cycle is never removed. Conversely, in an acyclic graph there is always a course with in-degree 0 among those remaining, so the process removes everything [Certain].

**Complexity.** Time O(V + E), space O(V + E) [Certain].

```python
from collections import deque

class Solution:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        adj = [[] for _ in range(numCourses)]
        indeg = [0] * numCourses
        for a, b in prerequisites:
            adj[b].append(a)
            indeg[a] += 1
        q = deque(c for c in range(numCourses) if indeg[c] == 0)
        taken = 0
        while q:
            c = q.popleft()
            taken += 1
            for d in adj[c]:
                indeg[d] -= 1
                if indeg[d] == 0:
                    q.append(d)
        return taken == numCourses
```

## Approach 2: DFS with three colours, iterative
**Idea.** White = unvisited, grey = on the current DFS path, black = finished. Reaching a grey node means a cycle.

**Why it works.** A directed graph has a cycle exactly when DFS finds an edge to a node still on the current path (a back edge). Black nodes are fully explored and cannot lead to a new cycle through them [Certain].

**Complexity.** Time O(V + E), space O(V + E); iterative, so long chains are safe [Certain].

```python
class Solution:
    def canFinish(self, numCourses: int, prerequisites: List[List[int]]) -> bool:
        adj = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            adj[b].append(a)
        color = [0] * numCourses               # 0 white, 1 grey, 2 black
        for s in range(numCourses):
            if color[s]:
                continue
            color[s] = 1
            stack = [(s, iter(adj[s]))]
            while stack:
                v, it = stack[-1]
                nxt = next(it, None)
                if nxt is None:
                    color[v] = 2
                    stack.pop()
                elif color[nxt] == 1:
                    return False
                elif color[nxt] == 0:
                    color[nxt] = 1
                    stack.append((nxt, iter(adj[nxt])))
        return True
```

## Interview choice
Approach 1 [Likely]; it also gives the order needed for Course Schedule II.
