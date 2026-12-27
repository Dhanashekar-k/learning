# 1971. Find if Path Exists in Graph: solutions

[LeetCode 1971](https://leetcode.com/problems/find-if-path-exists-in-graph/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Grow the reached set by full edge scans until stable.

**Complexity.** Time O(V·E), space O(V) [Certain].

```python
class Solution:
    def validPath(self, n: int, edges: List[List[int]], source: int, destination: int) -> bool:
        reached = {source}
        changed = True
        while changed:
            changed = False
            for a, b in edges:
                if (a in reached) != (b in reached):
                    reached.update((a, b))
                    changed = True
        return destination in reached
```

## Approach 1: BFS over adjacency lists
**Idea.** Standard BFS from the source. Traversals are taught on Days 22 to 24.

**Why it works.** BFS visits exactly the vertices connected to the source [Certain].

**Complexity.** Time O(V + E), space O(V + E) [Certain].

```python
from collections import deque

class Solution:
    def validPath(self, n: int, edges: List[List[int]], source: int, destination: int) -> bool:
        if source == destination:
            return True
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        seen = [False] * n
        seen[source] = True
        q = deque([source])
        while q:
            x = q.popleft()
            for y in adj[x]:
                if not seen[y]:
                    if y == destination:
                        return True
                    seen[y] = True
                    q.append(y)
        return False
```

## Approach 2: Union-find
**Idea.** Union the ends of every edge; check whether source and destination share a root. Union-find is taught on Day 25.

**Why it works.** After all unions, two vertices share a root exactly when they are connected [Certain].

**Complexity.** Time O((V + E)·α(V)), space O(V); no adjacency lists needed [Certain].

```python
class Solution:
    def validPath(self, n: int, edges: List[List[int]], source: int, destination: int) -> bool:
        parent = list(range(n))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        for a, b in edges:
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
        return find(source) == find(destination)
```

## Interview choice
Approach 1 [Likely]; Approach 2 is the natural choice if many connectivity queries follow.
