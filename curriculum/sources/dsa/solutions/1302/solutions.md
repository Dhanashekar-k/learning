# 1302. Deepest Leaves Sum: solutions

[LeetCode 1302](https://leetcode.com/problems/deepest-leaves-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Parent pointers; each node's depth by walking up; sum the deepest.

**Complexity.** Time O(n·h), space O(n) [Certain].

```python
class Solution:
    def deepestLeavesSum(self, root: Optional[TreeNode]) -> int:
        parent, nodes, stack = {root: None}, [], [root]
        while stack:
            x = stack.pop()
            nodes.append(x)
            for c in (x.left, x.right):
                if c:
                    parent[c] = x
                    stack.append(c)

        def depth(x):
            d = 0
            while parent[x]:
                x = parent[x]
                d += 1
            return d

        ds = {x: depth(x) for x in nodes}
        deepest = max(ds.values())
        return sum(x.val for x in nodes if ds[x] == deepest)
```

## Approach 1: BFS, sum of the last level
**Idea.** Level-order traversal; keep only the latest level's sum. Taught on Day 17.

**Why it works.** Each round processes exactly one level; the final round processes the deepest level, whose nodes are all leaves [Certain].

**Complexity.** Time O(n), space O(w) [Certain].

```python
from collections import deque

class Solution:
    def deepestLeavesSum(self, root: Optional[TreeNode]) -> int:
        q, s = deque([root]), 0
        while q:
            s = 0
            for _ in range(len(q)):
                x = q.popleft()
                s += x.val
                if x.left:
                    q.append(x.left)
                if x.right:
                    q.append(x.right)
        return s
```

## Approach 2: DFS tracking the deepest depth seen
**Idea.** Iterative DFS with depths: a deeper node resets the sum; a node at the current deepest depth adds to it.

**Why it works.** After processing all nodes, `deepest` is the maximum depth and `s` sums exactly the nodes at that depth [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def deepestLeavesSum(self, root: Optional[TreeNode]) -> int:
        deepest, s, stack = -1, 0, [(root, 0)]
        while stack:
            x, d = stack.pop()
            if d > deepest:
                deepest, s = d, x.val
            elif d == deepest:
                s += x.val
            if x.left:
                stack.append((x.left, d + 1))
            if x.right:
                stack.append((x.right, d + 1))
        return s
```

## Interview choice
Approach 1 [Likely]; it reads exactly like the problem statement.
