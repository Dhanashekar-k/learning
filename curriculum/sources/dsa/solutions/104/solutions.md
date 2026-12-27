# 104. Maximum Depth of Binary Tree: solutions

[LeetCode 104](https://leetcode.com/problems/maximum-depth-of-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Collect every root-to-leaf path and take the longest.

**Complexity.** Time O(n·h), space O(n·h) for the copied paths [Certain].

```python
class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        paths, stack = [], [(root, [])] if root else []
        while stack:
            node, path = stack.pop()
            path = path + [node.val]
            if not node.left and not node.right:
                paths.append(path)
            for child in (node.left, node.right):
                if child:
                    stack.append((child, path))
        return max((len(p) for p in paths), default=0)
```

## Approach 1: Recursive DFS
**Idea.** One plus the deeper subtree. Taught on Day 15.

**Why it works.** By induction on the tree: the longest path from a node goes through whichever child has the longer path, plus the node itself [Certain].

**Complexity.** Time O(n), space O(h) stack, up to 10^4 frames on a path-shaped tree [Certain].

```python
class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        return 1 + max(self.maxDepth(root.left), self.maxDepth(root.right))
```

## Approach 2: Level-order BFS, count the levels
**Idea.** Process the tree one level at a time; the number of levels is the depth. Taught on Day 17.

**Why it works.** Invariant: at the start of each round the queue holds exactly the nodes of the next level; the loop runs once per level [Certain].

**Complexity.** Time O(n), space O(w) for the widest level; no recursion [Certain].

```python
from collections import deque

class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        q, depth = deque([root]), 0
        while q:
            depth += 1
            for _ in range(len(q)):
                node = q.popleft()
                if node.left:
                    q.append(node.left)
                if node.right:
                    q.append(node.right)
        return depth
```

## Approach 3: Iterative DFS with an explicit stack
**Idea.** Push `(node, depth)` pairs and track the maximum depth seen.

**Why it works.** Every node is pushed once with its correct depth (its parent's plus one) [Certain].

**Complexity.** Time O(n), space O(h) for the stack; no recursion limit [Certain].

```python
class Solution:
    def maxDepth(self, root: Optional[TreeNode]) -> int:
        best, stack = 0, [(root, 1)] if root else []
        while stack:
            node, d = stack.pop()
            best = max(best, d)
            if node.left:
                stack.append((node.left, d + 1))
            if node.right:
                stack.append((node.right, d + 1))
        return best
```

## Interview choice
Approach 1 [Likely]; mention the recursion-depth caveat for skewed trees and offer Approach 2 or 3 as the fix.
