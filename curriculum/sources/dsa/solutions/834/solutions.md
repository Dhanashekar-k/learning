# 834. Sum of Distances in Tree: solutions

[LeetCode 834](https://leetcode.com/problems/sum-of-distances-in-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** BFS from every node.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def sumOfDistancesInTree(self, n: int, edges: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        out = []
        for s in range(n):
            d = [-1] * n
            d[s] = 0
            q = deque([s])
            while q:
                u = q.popleft()
                for v in adj[u]:
                    if d[v] < 0:
                        d[v] = d[u] + 1
                        q.append(v)
            out.append(sum(d))
        return out
```

## Approach 1: Rerooting with two passes
**Idea.** Sizes and the root's answer bottom-up, then shift the root top-down. Rerooting is taught on Day 44.

**Why it works.** Moving the root from p to its child c decreases the distance to each of the size(c) nodes in c's subtree by 1 and increases it for the other n − size(c) nodes by 1, so ans[c] = ans[p] + n − 2·size(c) [Certain]. Both passes use an explicit order, so depth is not a concern.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def sumOfDistancesInTree(self, n: int, edges: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(n)]
        for a, b in edges:
            adj[a].append(b)
            adj[b].append(a)
        parent = [-1] * n
        depth = [0] * n
        order = [0]
        seen = [False] * n
        seen[0] = True
        for u in order:
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    parent[v] = u
                    depth[v] = depth[u] + 1
                    order.append(v)
        size = [1] * n
        for u in reversed(order):
            if parent[u] >= 0:
                size[parent[u]] += size[u]
        ans = [0] * n
        ans[0] = sum(depth)
        for u in order[1:]:
            ans[u] = ans[parent[u]] + n - 2 * size[u]
        return ans
```

## Interview choice
Approach 1 [Likely]; derive the shift rule on a picture before coding.
