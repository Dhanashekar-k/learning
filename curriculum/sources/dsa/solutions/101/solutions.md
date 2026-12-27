# 101. Symmetric Tree: solutions

[LeetCode 101](https://leetcode.com/problems/symmetric-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Level lists with placeholders must be palindromes.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def isSymmetric(self, root: Optional[TreeNode]) -> bool:
        level = [root]
        while any(level):
            vals = [n.val if n else None for n in level]
            if vals != vals[::-1]:
                return False
            level = [c for n in level for c in ((n.left, n.right) if n else (None, None))]
        return True
```

## Approach 1: Mirror recursion
**Idea.** Compare the tree with its mirror pairwise. Tree DFS is taught on Day 16.

**Why it works.** A tree is symmetric exactly when its left subtree is the mirror of its right subtree, and two trees are mirrors exactly when their roots match and each one's left child mirrors the other's right child [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def isSymmetric(self, root: Optional[TreeNode]) -> bool:
        def mirror(a, b):
            if a is None or b is None:
                return a is b
            return a.val == b.val and mirror(a.left, b.right) and mirror(a.right, b.left)
        return mirror(root.left, root.right)
```

## Interview choice
Approach 1 [Likely].
