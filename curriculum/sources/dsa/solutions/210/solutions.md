# 210. Course Schedule II: solutions

[LeetCode 210](https://leetcode.com/problems/course-schedule-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Several orders can be correct; the checker accepts any permutation of all courses that respects every prerequisite, and requires `[]` exactly when the brute force finds a cycle.

## Brute force
**Idea.** Repeated passes appending ready courses.

**Complexity.** Time O(V·(V + E)), space O(V + E) [Certain].

```python
class Solution:
    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:
        need = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            need[a].append(b)
        placed, order = [False] * numCourses, []
        changed = True
        while changed:
            changed = False
            for c in range(numCourses):
                if not placed[c] and all(placed[b] for b in need[c]):
                    placed[c] = changed = True
                    order.append(c)
        return order if len(order) == numCourses else []
```

## Approach 1: Kahn's algorithm
**Idea.** Output courses as their remaining prerequisite count reaches zero. Taught on Day 24.

**Why it works.** A course is output only after all its prerequisites were output (its in-degree counted them). If a cycle exists, its courses never reach zero and the order is short [Certain].

**Complexity.** Time O(V + E), space O(V + E) [Certain].

```python
from collections import deque

class Solution:
    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(numCourses)]
        indeg = [0] * numCourses
        for a, b in prerequisites:
            adj[b].append(a)
            indeg[a] += 1
        q = deque(c for c in range(numCourses) if indeg[c] == 0)
        order = []
        while q:
            c = q.popleft()
            order.append(c)
            for d in adj[c]:
                indeg[d] -= 1
                if indeg[d] == 0:
                    q.append(d)
        return order if len(order) == numCourses else []
```

## Approach 2: DFS post-order, reversed
**Idea.** Iterative three-colour DFS on the b → a edges; append a course when it finishes; a grey neighbour means a cycle; reverse the finish order.

**Why it works.** In a DAG, every course finishes after all courses reachable from it (its dependents), so reversed finish order puts each prerequisite before its dependents [Certain].

**Complexity.** Time O(V + E), space O(V + E) [Certain].

```python
class Solution:
    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(numCourses)]
        for a, b in prerequisites:
            adj[b].append(a)
        color, finished = [0] * numCourses, []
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
                    finished.append(v)
                    stack.pop()
                elif color[nxt] == 1:
                    return []
                elif color[nxt] == 0:
                    color[nxt] = 1
                    stack.append((nxt, iter(adj[nxt])))
        return finished[::-1]
```

## Interview choice
Approach 1 [Likely]; it is the same code as Course Schedule plus the output list.
