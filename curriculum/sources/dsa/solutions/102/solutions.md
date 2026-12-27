# 102. Binary Tree Level Order Traversal: solutions

[LeetCode 102](https://leetcode.com/problems/binary-tree-level-order-traversal/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** One traversal per depth, collecting that depth's nodes left to right.

**Complexity.** Time O(n·h), space O(h) [Certain].

```python
class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        def at_depth(node, d, out):
            if node is None:
                return out
            if d == 0:
                out.append(node.val)
            else:
                at_depth(node.left, d - 1, out)
                at_depth(node.right, d - 1, out)
            return out

        levels, d = [], 0
        while True:
            row = at_depth(root, d, [])
            if not row:
                return levels
            levels.append(row)
            d += 1
```

## Approach 1: BFS one level per round
**Idea.** Process exactly `len(q)` nodes per round. Taught on Day 17.

**Why it works.** Invariant: at the start of each round the queue holds exactly the next level, left to right. Popping those nodes in order and appending their children left to right leaves exactly the following level [Certain].

**Complexity.** Time O(n), space O(w) for the widest level [Certain].

```python
from collections import deque

class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        if root is None:
            return []
        out, q = [], deque([root])
        while q:
            level = []
            for _ in range(len(q)):
                node = q.popleft()
                level.append(node.val)
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
            out.append(level)
        return out
```

## Approach 2: DFS with a depth index
**Idea.** Preorder DFS (left before right) appending each value to `out[depth]`, creating the list when a new depth is reached.

**Why it works.** Preorder with left first visits the nodes of any one depth in left-to-right order, so each `out[d]` is filled in the right order [Certain].

**Complexity.** Time O(n), space O(h) stack [Certain].

```python
class Solution:
    def levelOrder(self, root: Optional[TreeNode]) -> List[List[int]]:
        out = []
        stack = [(root, 0)] if root else []
        while stack:
            node, d = stack.pop()
            if d == len(out):
                out.append([])
            out[d].append(node.val)
            if node.right:
                stack.append((node.right, d + 1))
            if node.left:
                stack.append((node.left, d + 1))
        return out
```

## Interview choice
Approach 1 [Likely]; it is the template for most "per level" tree questions (right side view, zigzag, level averages).
