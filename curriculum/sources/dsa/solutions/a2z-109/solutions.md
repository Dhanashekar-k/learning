# Construct a BT from Postorder and Inorder: solutions

[Construct Binary Tree from Inorder and Postorder Traversal (LeetCode 106, Striver A2Z item)](https://leetcode.com/problems/construct-binary-tree-from-inorder-and-postorder-traversal/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Recursion on slices with index().

**Complexity.** Time O(n^2), space O(n^2) [Certain].

```python
class Solution:
    def buildTree(self, inorder: List[int], postorder: List[int]) -> Optional[TreeNode]:
        if not inorder:
            return None
        v = postorder[-1]
        i = inorder.index(v)
        return TreeNode(v, self.buildTree(inorder[:i], postorder[:i]), self.buildTree(inorder[i + 1:], postorder[i:-1]))
```

## Approach 1: Index map and bounds
**Idea.** Consume postorder from the end with an inorder index map. Taught on Day 16.

**Why it works.** Read backwards, postorder is root, right subtree, left subtree; so after taking a root, the next values belong to its right subtree, whose inorder range is right of the root. Recursing right then left consumes postorder in exactly that order [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def buildTree(self, inorder: List[int], postorder: List[int]) -> Optional[TreeNode]:
        import sys
        sys.setrecursionlimit(max(sys.getrecursionlimit(), 2 * len(inorder) + 100))
        pos = {v: i for i, v in enumerate(inorder)}
        k = len(postorder) - 1

        def build(lo, hi):
            nonlocal k
            if lo > hi:
                return None
            v = postorder[k]
            k -= 1
            mid = pos[v]
            node = TreeNode(v)
            node.right = build(mid + 1, hi)
            node.left = build(lo, mid - 1)
            return node

        return build(0, len(inorder) - 1)
```

## Interview choice
Approach 1 [Likely].
