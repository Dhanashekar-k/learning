# Inorder Traversal: solutions

[Inorder Traversal (LeetCode 94, Striver A2Z item)](https://leetcode.com/problems/binary-tree-inorder-traversal/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Recursion.

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def inorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        out = []

        def go(node):
            if node is None:
                return
            go(node.left)
            out.append(node.val)
            go(node.right)

        go(root)
        return out
```

## Approach 1: Explicit stack
**Idea.** Push the left spine, pop, visit, then move to the right child. Taught on Day 16.

**Why it works.** The stack holds the ancestors whose left subtree is being processed; popping one means its left subtree is done, so visiting it and then its right subtree is exactly inorder [Certain].

**Complexity.** Time O(n), space O(h) for the stack [Certain].

```python
class Solution:
    def inorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        out, st, cur = [], [], root
        while cur or st:
            while cur:
                st.append(cur)
                cur = cur.left
            cur = st.pop()
            out.append(cur.val)
            cur = cur.right
        return out
```

## Approach 2: Morris traversal
**Idea.** Thread each node's inorder predecessor back to it, so no stack is needed.

**Why it works.** Before descending left, the rightmost node of the left subtree gets a temporary link back to the current node; when the walk returns along that link, the left subtree is finished, the link is removed, the node is visited and the walk moves right. Every link is created and removed once, so the tree is restored [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def inorderTraversal(self, root: Optional[TreeNode]) -> List[int]:
        out, cur = [], root
        while cur:
            if cur.left is None:
                out.append(cur.val)
                cur = cur.right
            else:
                pre = cur.left
                while pre.right and pre.right is not cur:
                    pre = pre.right
                if pre.right is None:
                    pre.right = cur
                    cur = cur.left
                else:
                    pre.right = None
                    out.append(cur.val)
                    cur = cur.right
        return out
```

## Interview choice
Approach 1 [Likely]; mention Morris traversal for O(1) extra space.
