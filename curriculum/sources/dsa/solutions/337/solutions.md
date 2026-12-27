# 337. House Robber III: solutions

[LeetCode 337](https://leetcode.com/problems/house-robber-iii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Rob the node and its grandchildren, or its children.

**Complexity.** Time exponential, space O(h) recursion [Certain].

```python
class Solution:
    def rob(self, root: Optional[TreeNode]) -> int:
        def go(node):
            if node is None:
                return 0
            take = node.val
            for c in (node.left, node.right):
                if c:
                    take += go(c.left) + go(c.right)
            return max(take, go(node.left) + go(node.right))
        return go(root)
```

## Approach 1: Iterative post-order with (take, skip) pairs
**Idea.** Each node reports its best with and without itself. Tree DP is taught on Day 44.

**Why it works.** If a node is robbed its children cannot be, so their skip values are used; if it is skipped each child is free, so each child's better value is used. These two cases cover every valid set in the subtree [Certain]. The explicit stack avoids recursion depth limits on a 10^4-deep path.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def rob(self, root: Optional[TreeNode]) -> int:
        best = {None: (0, 0)}
        stack = [(root, False)]
        while stack:
            node, done = stack.pop()
            if node is None:
                continue
            if done:
                lt, ls = best[node.left]
                rt, rs = best[node.right]
                best[node] = (node.val + ls + rs, max(lt, ls) + max(rt, rs))
            else:
                stack.append((node, True))
                stack.append((node.left, False))
                stack.append((node.right, False))
        return max(best[root])
```

## Approach 2: Recursive pair DP
**Idea.** The same pairs computed recursively.

**Why it works.** Same argument [Certain]. Depth reaches n on a path, so the limit is raised [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
import sys

class Solution:
    def rob(self, root: Optional[TreeNode]) -> int:
        sys.setrecursionlimit(100000)

        def go(node):
            if node is None:
                return 0, 0
            lt, ls = go(node.left)
            rt, rs = go(node.right)
            return node.val + ls + rs, max(lt, ls) + max(rt, rs)

        return max(go(root))
```

## Interview choice
Approach 2 to explain, Approach 1 if depth is a concern [Likely].
