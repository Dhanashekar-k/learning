# 802. Find Eventual Safe States: solutions

[LeetCode 802](https://leetcode.com/problems/find-eventual-safe-states/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Reachable sets and cycle membership.

**Complexity.** Time O(n · (n + m)), space O(n²) [Certain].

```python
class Solution:
    def eventualSafeNodes(self, graph: List[List[int]]) -> List[int]:
        n = len(graph)
        reach = []
        for s in range(n):
            seen, stack = set(), list(graph[s])
            while stack:
                v = stack.pop()
                if v not in seen:
                    seen.add(v)
                    stack.extend(graph[v])
            reach.append(seen)
        on_cycle = [v in reach[v] for v in range(n)]
        return [u for u in range(n) if not on_cycle[u] and not any(on_cycle[v] for v in reach[u])]
```

## Approach 1: Reverse graph with out-degree peeling
**Idea.** Kahn's algorithm on out-degrees. Topological order is taught on Day 24.

**Why it works.** A node is safe exactly when all successors are safe; peeling nodes whose remaining out-degree is 0 proves safety in that order, and nodes on or leading into a cycle never reach 0 [Certain].

**Complexity.** Time O(n + m), space O(n + m) [Certain].

```python
from collections import deque

class Solution:
    def eventualSafeNodes(self, graph: List[List[int]]) -> List[int]:
        n = len(graph)
        rev = [[] for _ in range(n)]
        out = [len(g) for g in graph]
        for u, g in enumerate(graph):
            for v in g:
                rev[v].append(u)
        q = deque(u for u in range(n) if out[u] == 0)
        safe = [False] * n
        while q:
            v = q.popleft()
            safe[v] = True
            for u in rev[v]:
                out[u] -= 1
                if out[u] == 0:
                    q.append(u)
        return [u for u in range(n) if safe[u]]
```

## Approach 2: Three-colour DFS
**Idea.** Grey nodes are on the stack or proven unsafe; black nodes are safe. Cycle detection is taught on Day 24.

**Why it works.** Meeting a grey node means a cycle is reachable, so every node on the current stack is unsafe and stays grey; a node becomes black only after all successors are black [Certain].

**Complexity.** Time O(n + m), space O(n) [Certain].

```python
class Solution:
    def eventualSafeNodes(self, graph: List[List[int]]) -> List[int]:
        n = len(graph)
        color = [0] * n
        for s in range(n):
            if color[s]:
                continue
            color[s] = 1
            stack = [(s, 0)]
            while stack:
                u, i = stack[-1]
                if i == len(graph[u]):
                    color[u] = 2
                    stack.pop()
                    continue
                stack[-1] = (u, i + 1)
                v = graph[u][i]
                if color[v] == 0:
                    color[v] = 1
                    stack.append((v, 0))
                elif color[v] == 1:
                    stack.clear()
        return [u for u in range(n) if color[u] == 2]
```

## Interview choice
Approach 1 or 2 [Likely]; Approach 1 avoids recursion entirely.
