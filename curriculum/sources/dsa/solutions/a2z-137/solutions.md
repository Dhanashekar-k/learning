# Preorder Traversal: solutions

[Preorder Traversal (LeetCode 144, Striver A2Z item)](https://leetcode.com/problems/binary-tree-preorder-traversal/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Recursion.

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def preorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        out = []

        def go(node):
            if node is None:
                return
            out.append(node.val)
            go(node.left)
            go(node.right)

        go(root)
        return out
```

## Approach 1: Explicit stack
**Idea.** Pop, visit, push right then left. Taught on Day 16.

**Why it works.** Pushing the right child before the left makes the left subtree pop first, so nodes come out as node, left subtree, right subtree [Certain].

**Complexity.** Time O(n), space O(h) for the stack [Certain].

```python
class Solution:
    def preorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        out, st = [], [root] if root else []
        while st:
            x = st.pop()
            out.append(x.val)
            if x.right:
                st.append(x.right)
            if x.left:
                st.append(x.left)
        return out
```

## Interview choice
Approach 1 [Likely]; mention Morris traversal for O(1) extra space.
