# 112. Path Sum: solutions

[LeetCode 112](https://leetcode.com/problems/path-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Collect every root-to-leaf path and sum it.

**Complexity.** Time O(n·h), space O(n·h) [Certain].

```python
class Solution:
    def hasPathSum(self, root: Optional[TreeNode], targetSum: int) -> bool:
        paths, stack = [], [(root, [])] if root else []
        while stack:
            node, path = stack.pop()
            path = path + [node.val]
            if not node.left and not node.right:
                paths.append(path)
            for child in (node.left, node.right):
                if child:
                    stack.append((child, path))
        return any(sum(p) == targetSum for p in paths)
```

## Approach 1: Recursive DFS with the remaining sum
**Idea.** Subtract each node's value on the way down; check at leaves. Taught on Day 16.

**Why it works.** Invariant: the call on a node receives target minus the sum of its strict ancestors, so at a leaf the path sums to target exactly when the leaf's value equals what remains [Certain].

**Complexity.** Time O(n), space O(h) stack [Certain].

```python
class Solution:
    def hasPathSum(self, root: Optional[TreeNode], targetSum: int) -> bool:
        if root is None:
            return False
        if root.left is None and root.right is None:
            return root.val == targetSum
        rest = targetSum - root.val
        return self.hasPathSum(root.left, rest) or self.hasPathSum(root.right, rest)
```

## Approach 2: Iterative DFS with running sums
**Idea.** Push `(node, sum including node)`; at a leaf compare with the target.

**Why it works.** Each node is pushed once with the exact sum of its root path [Certain].

**Complexity.** Time O(n), space O(h) [Certain]. No recursion limit.

```python
class Solution:
    def hasPathSum(self, root: Optional[TreeNode], targetSum: int) -> bool:
        stack = [(root, root.val)] if root else []
        while stack:
            node, s = stack.pop()
            if not node.left and not node.right and s == targetSum:
                return True
            if node.left:
                stack.append((node.left, s + node.left.val))
            if node.right:
                stack.append((node.right, s + node.right.val))
        return False
```

## Interview choice
Approach 1 [Likely]. Name the two traps aloud: no pruning with negative values, and a one-child node is not a leaf.
