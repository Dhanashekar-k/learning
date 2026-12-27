# Flatten Binary Tree to Linked List: solutions

[Flatten Binary Tree to Linked List (LeetCode 114, Striver A2Z item)](https://leetcode.com/problems/flatten-binary-tree-to-linked-list/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker returns the serialised tree after the call and checks that every left pointer is None.

## Brute force
**Idea.** Preorder list, then relink.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def flatten(self, root: Optional[TreeNode]) -> None:
        order, st = [], [root] if root else []
        while st:
            x = st.pop()
            order.append(x)
            if x.right:
                st.append(x.right)
            if x.left:
                st.append(x.left)
        for a, b in zip(order, order[1:] + [None]):
            a.left, a.right = None, b
```

## Approach 1: Splice the left subtree in place (Morris-style)
**Idea.** Move each left subtree into the right chain.

**Why it works.** For node cur, preorder visits cur, then its left subtree, then its right subtree; linking the left subtree's last preorder node (its rightmost node) to cur.right and moving the left subtree to the right produces exactly that order, and repeating down the chain flattens everything [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def flatten(self, root: Optional[TreeNode]) -> None:
        cur = root
        while cur:
            if cur.left:
                pre = cur.left
                while pre.right:
                    pre = pre.right
                pre.right = cur.right
                cur.right = cur.left
                cur.left = None
            cur = cur.right
```

## Interview choice
Approach 1 [Likely]; the reverse-postorder recursion is another common answer.
