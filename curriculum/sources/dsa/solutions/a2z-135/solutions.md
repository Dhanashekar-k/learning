# Postorder Traversal: solutions

[Postorder Traversal (LeetCode 145, Striver A2Z item)](https://leetcode.com/problems/binary-tree-postorder-traversal/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Recursion.

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def postorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        out = []

        def go(node):
            if node is None:
                return
            go(node.left)
            go(node.right)
            out.append(node.val)

        go(root)
        return out
```

## Approach 1: Reversed root-right-left order
**Idea.** A preorder that visits right before left, reversed, is postorder. Taught on Day 16.

**Why it works.** The modified preorder emits node, right subtree, left subtree; reversing that sequence gives left subtree, right subtree, node, which is postorder [Certain].

**Complexity.** Time O(n), space O(h) for the stack [Certain].

```python
class Solution:
    def postorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        out, st = [], [root] if root else []
        while st:
            x = st.pop()
            out.append(x.val)
            if x.left:
                st.append(x.left)
            if x.right:
                st.append(x.right)
        return out[::-1]
```

## Interview choice
Approach 1 [Likely]; mention Morris traversal for O(1) extra space.
