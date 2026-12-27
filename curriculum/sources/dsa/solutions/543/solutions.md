# 543. Diameter of Binary Tree: solutions

[LeetCode 543](https://leetcode.com/problems/diameter-of-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** At every node, compute both subtree heights from scratch.

**Complexity.** Time O(n·h), space O(h) [Certain].

```python
class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        def height(node):
            return 0 if node is None else 1 + max(height(node.left), height(node.right))

        best, stack = 0, [root]
        while stack:
            node = stack.pop()
            if node:
                best = max(best, height(node.left) + height(node.right))
                stack += [node.left, node.right]
        return best
```

## Approach 1: Post-order DFS returning heights
**Idea.** Compute heights bottom-up and update the diameter at each node. Taught on Day 16.

**Why it works.** Every path has a unique highest node v; the longest path with highest node v goes down the deepest branch on each side, so its length is `height(v.left) + height(v.right)` (heights counted in nodes). Taking the maximum over all v covers every path [Certain].

**Complexity.** Time O(n), space O(h) stack [Certain].

```python
class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        best = 0

        def h(node):
            nonlocal best
            if node is None:
                return 0
            l, r = h(node.left), h(node.right)
            best = max(best, l + r)
            return 1 + max(l, r)

        h(root)
        return best
```

## Approach 2: Iterative post-order with a height map
**Idea.** Visit nodes in post-order with an explicit stack, storing each node's height in a dictionary.

**Why it works.** The same recurrence; post-order guarantees both children's heights are stored before the parent is processed [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. No recursion limit on path-shaped trees.

```python
class Solution:
    def diameterOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        height, best = {None: 0}, 0
        stack = [(root, False)]
        while stack:
            node, done = stack.pop()
            if node is None:
                continue
            if done:
                l, r = height[node.left], height[node.right]
                best = max(best, l + r)
                height[node] = 1 + max(l, r)
            else:
                stack += [(node, True), (node.right, False), (node.left, False)]
        return best
```

## Interview choice
Approach 1 [Likely]. Say "every path has a highest node" first; the code follows.
