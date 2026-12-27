# 235. Lowest Common Ancestor of a Binary Search Tree: solutions

[LeetCode 235](https://leetcode.com/problems/lowest-common-ancestor-of-a-binary-search-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** The general binary-tree LCA, ignoring the ordering.

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        if root is None or root is p or root is q:
            return root
        l = self.lowestCommonAncestor(root.left, p, q)
        r = self.lowestCommonAncestor(root.right, p, q)
        return root if l and r else (l or r)
```

## Approach 1: Iterative walk steered by values
**Idea.** Go left while both are smaller, right while both are larger; stop at the split. Taught on Day 17.

**Why it works.** Invariant: the current subtree contains both p and q (true at the root). If both values are smaller than the node, both lie in the left subtree, so the LCA does too; symmetrically for larger. Otherwise p and q are on different sides or one is the node itself, so no deeper node has both as descendants: the node is the LCA [Certain].

**Complexity.** Time O(h), space O(1) [Certain].

```python
class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        node = root
        while True:
            if p.val < node.val and q.val < node.val:
                node = node.left
            elif p.val > node.val and q.val > node.val:
                node = node.right
            else:
                return node
```

## Approach 2: Recursive walk steered by values
**Idea.** The same decision, recursing into one side.

**Why it works.** Same invariant as Approach 1 [Certain].

**Complexity.** Time O(h), space O(h) stack [Certain].

```python
class Solution:
    def lowestCommonAncestor(self, root: 'TreeNode', p: 'TreeNode', q: 'TreeNode') -> 'TreeNode':
        if p.val < root.val and q.val < root.val:
            return self.lowestCommonAncestor(root.left, p, q)
        if p.val > root.val and q.val > root.val:
            return self.lowestCommonAncestor(root.right, p, q)
        return root
```

## Interview choice
Approach 1 [Likely]: O(1) space and five lines. Contrast it with the general tree version (236) to show you used the ordering.
