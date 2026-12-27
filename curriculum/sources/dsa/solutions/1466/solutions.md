# 1466. Reorder Routes to Make All Paths Lead to the City Zero: solutions

[LeetCode 1466](https://leetcode.com/problems/reorder-routes-to-make-all-paths-lead-to-the-city-zero/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each road, remove it and see which side city 0 is on.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def minReorder(self, n: int, connections: List[List[int]]) -> int:
        adj = [[] for _ in range(n)]
        for i, (a, b) in enumerate(connections):
            adj[a].append((b, i))
            adj[b].append((a, i))
        flips = 0
        for skip, (a, b) in enumerate(connections):
            seen, stack = {a}, [a]
            while stack:
                x = stack.pop()
                for y, i in adj[x]:
                    if i != skip and y not in seen:
                        seen.add(y)
                        stack.append(y)
            flips += 0 in seen          # 0 on a's side: the road a -> b points away from 0
        return flips
```

## Approach 1: One traversal from city 0 with direction costs
**Idea.** Walk the undirected tree from 0; count roads used in their original direction. Taught on Day 24.

**Why it works.** In a tree, the traversal from 0 uses every road exactly once, moving away from 0. A road a → b used from a to b points away from 0 and must be reversed; one used from b to a already points towards 0 [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def minReorder(self, n: int, connections: List[List[int]]) -> int:
        adj = [[] for _ in range(n)]
        for a, b in connections:
            adj[a].append((b, 1))
            adj[b].append((a, 0))
        seen, stack, flips = [False] * n, [0], 0
        seen[0] = True
        while stack:
            x = stack.pop()
            for y, cost in adj[x]:
                if not seen[y]:
                    seen[y] = True
                    flips += cost
                    stack.append(y)
        return flips
```

## Approach 2: Depths from city 0
**Idea.** Compute each city's depth from 0 in the undirected tree; road a → b needs reversing exactly when b is deeper than a.

**Why it works.** In a rooted tree, every road joins a parent and its child; it points away from the root exactly when it goes from the shallower to the deeper city [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def minReorder(self, n: int, connections: List[List[int]]) -> int:
        adj = [[] for _ in range(n)]
        for a, b in connections:
            adj[a].append(b)
            adj[b].append(a)
        depth = [-1] * n
        depth[0] = 0
        q = deque([0])
        while q:
            x = q.popleft()
            for y in adj[x]:
                if depth[y] < 0:
                    depth[y] = depth[x] + 1
                    q.append(y)
        return sum(depth[b] > depth[a] for a, b in connections)
```

## Interview choice
Approach 1 [Likely]; state the cost-1/cost-0 edge trick up front.
