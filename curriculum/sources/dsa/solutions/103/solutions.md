# 103. Binary Tree Zigzag Level Order Traversal: solutions

[LeetCode 103](https://leetcode.com/problems/binary-tree-zigzag-level-order-traversal/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Depth lists, reversed on odd depths.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def zigzagLevelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        levels = []

        def go(n, d):
            if n is None:
                return
            if d == len(levels):
                levels.append([])
            levels[d].append(n.val)
            go(n.left, d + 1)
            go(n.right, d + 1)

        go(root, 0)
        return [lv[::-1] if d % 2 else lv for d, lv in enumerate(levels)]
```

## Approach 1: BFS with alternating output order
**Idea.** Reverse odd levels when storing. BFS is taught on Day 17.

**Why it works.** BFS yields each level left to right; reversing the stored copy on odd levels gives the zigzag without disturbing the queue [Certain].

**Complexity.** Time O(n), space O(width) [Certain].

```python
from collections import deque

class Solution:
    def zigzagLevelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        if root is None:
            return []
        out, q, d = [], deque([root]), 0
        while q:
            level = []
            for _ in range(len(q)):
                x = q.popleft()
                level.append(x.val)
                if x.left:
                    q.append(x.left)
                if x.right:
                    q.append(x.right)
            out.append(level[::-1] if d % 2 else level)
            d += 1
        return out
```

## Interview choice
Approach 1 [Likely].
