# 199. Binary Tree Right Side View: solutions

[LeetCode 199](https://leetcode.com/problems/binary-tree-right-side-view/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Coordinates per node; keep the largest position at each depth.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        best = {}
        stack = [(root, 0, 0)] if root else []
        while stack:
            node, d, pos = stack.pop()
            if d not in best or pos > best[d][0]:
                best[d] = (pos, node.val)
            if node.left:
                stack.append((node.left, d + 1, 2 * pos))
            if node.right:
                stack.append((node.right, d + 1, 2 * pos + 1))
        return [best[d][1] for d in range(len(best))]
```

## Approach 1: BFS, last node of each level
**Idea.** Level-by-level BFS; record the last node of each round. Taught on Day 17.

**Why it works.** Each round pops one whole level in left-to-right order, so the last node popped is the rightmost node at that depth, which no other node hides [Certain].

**Complexity.** Time O(n), space O(w) [Certain].

```python
from collections import deque

class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        if root is None:
            return []
        out, q = [], deque([root])
        while q:
            for i in range(len(q)):
                node = q.popleft()
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
            out.append(node.val)
        return out
```

## Approach 2: DFS right child first, first node per depth
**Idea.** Preorder visiting the right child before the left; the first node reached at each new depth is visible.

**Why it works.** Right-first preorder reaches, at each depth, the rightmost node of that depth before any other node of that depth [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def rightSideView(self, root: Optional[TreeNode]) -> List[int]:
        out = []
        stack = [(root, 0)] if root else []
        while stack:
            node, d = stack.pop()
            if d == len(out):
                out.append(node.val)
            if node.left:
                stack.append((node.left, d + 1))
            if node.right:
                stack.append((node.right, d + 1))
        return out
```

## Interview choice
Approach 1 [Likely]; it reuses the level-order template directly.
