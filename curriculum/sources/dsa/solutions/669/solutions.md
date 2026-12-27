# 669. Trim a Binary Search Tree: solutions

[LeetCode 669](https://leetcode.com/problems/trim-a-binary-search-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Filter the preorder sequence to the range and rebuild by BST insertion.

**Why the rebuild matches.** Trimming replaces a removed node by its trimmed in-range subtree, so the trimmed tree's preorder is the original preorder with out-of-range values deleted; and inserting a BST's preorder into an empty BST reproduces it [Certain].

**Complexity.** Time O(n·h), space O(n) [Certain].

```python
class Solution:
    def trimBST(self, root: Optional[TreeNode], low: int, high: int) -> Optional[TreeNode]:
        pre, stack = [], [root]
        while stack:
            x = stack.pop()
            if x:
                pre.append(x.val)
                stack += [x.right, x.left]
        new_root = None
        for v in pre:
            if not low <= v <= high:
                continue
            node = TreeNode(v)
            if new_root is None:
                new_root = node
                continue
            cur = new_root
            while True:
                side = "left" if v < cur.val else "right"
                if getattr(cur, side) is None:
                    setattr(cur, side, node)
                    break
                cur = getattr(cur, side)
        return new_root
```

## Approach 1: Recursive trim
**Idea.** Out-of-range nodes are replaced by their trimmed subtree on the in-range side. Taught on Day 17.

**Why it works.** If `node.val < low`, every value in its left subtree is smaller still, so all of it goes, and the answer for this subtree is the trimmed right subtree; symmetrically for `> high`. An in-range node stays and its children are trimmed independently [Certain].

**Complexity.** Time O(n), space O(h) stack [Certain].

```python
class Solution:
    def trimBST(self, root: Optional[TreeNode], low: int, high: int) -> Optional[TreeNode]:
        if root is None:
            return None
        if root.val < low:
            return self.trimBST(root.right, low, high)
        if root.val > high:
            return self.trimBST(root.left, low, high)
        root.left = self.trimBST(root.left, low, high)
        root.right = self.trimBST(root.right, low, high)
        return root
```

## Approach 2: Iterative, fix the root then both spines
**Idea.** Move the root until it is in range. Then walk down the left side: whenever a left child is below `low`, replace it with its right child; repeat. Do the mirror image on the right side.

**Why it works.** Once the root is in range, the only nodes below `low` lie on the left side; a too-small left child's left subtree is entirely too small, and its right subtree takes its place. The walk only follows in-range nodes, so every violation on that side is reached [Certain].

**Complexity.** Time O(n) in the worst case (each step either moves down the tree or unlinks a node), space O(1) [Certain].

```python
class Solution:
    def trimBST(self, root: Optional[TreeNode], low: int, high: int) -> Optional[TreeNode]:
        while root and not low <= root.val <= high:
            root = root.right if root.val < low else root.left
        if root is None:
            return None
        node = root
        while node:
            while node.left and node.left.val < low:
                node.left = node.left.right
            node = node.left
        node = root
        while node:
            while node.right and node.right.val > high:
                node.right = node.right.left
            node = node.right
        return root
```

## Interview choice
Approach 1 [Likely]; Approach 2 is the answer to "without recursion".
