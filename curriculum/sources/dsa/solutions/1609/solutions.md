# 1609. Even Odd Tree: solutions

[LeetCode 1609](https://leetcode.com/problems/even-odd-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Gather levels with a pre-order DFS, then check them.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def isEvenOddTree(self, root: Optional[TreeNode]) -> bool:
        levels = []
        stack = [(root, 0)]
        while stack:
            node, d = stack.pop()
            if node is None:
                continue
            if d == len(levels):
                levels.append([])
            levels[d].append(node.val)
            stack.append((node.right, d + 1))
            stack.append((node.left, d + 1))
        for d, vals in enumerate(levels):
            if d % 2 == 0:
                if any(v % 2 == 0 for v in vals) or any(a >= b for a, b in zip(vals, vals[1:])):
                    return False
            else:
                if any(v % 2 for v in vals) or any(a <= b for a, b in zip(vals, vals[1:])):
                    return False
        return True
```

## Approach 1: BFS with a per-level previous value
**Idea.** Compare each node with its left neighbour on the level. BFS is taught on Day 17.

**Why it works.** BFS visits each level left to right; the conditions are exactly a parity test plus a comparison with the previous value on the same level [Certain].

**Complexity.** Time O(n), space O(width) [Certain].

```python
from collections import deque

class Solution:
    def isEvenOddTree(self, root: Optional[TreeNode]) -> bool:
        q = deque([root])
        level = 0
        while q:
            prev = float("-inf") if level % 2 == 0 else float("inf")
            for _ in range(len(q)):
                node = q.popleft()
                v = node.val
                if level % 2 == 0:
                    if v % 2 == 0 or v <= prev:
                        return False
                else:
                    if v % 2 == 1 or v >= prev:
                        return False
                prev = v
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
            level += 1
        return True
```

## Interview choice
Approach 1 [Likely].
