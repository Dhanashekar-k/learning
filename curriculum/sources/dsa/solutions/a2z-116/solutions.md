# Boundary Traversal: solutions

[Boundary of Binary Tree (LeetCode 545, Striver A2Z item)](https://leetcode.com/problems/boundary-of-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Mark roles, then assemble.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def boundaryOfBinaryTree(self, root: Optional[TreeNode]) -> List[int]:
        def leaf(n):
            return n.left is None and n.right is None
        if leaf(root):
            return [root.val]
        left_ids, right_ids = [], []
        n = root.left
        while n:
            left_ids.append(n)
            n = n.left or n.right
        n = root.right
        while n:
            right_ids.append(n)
            n = n.right or n.left
        leaves, st = [], [root]
        while st:
            x = st.pop()
            if leaf(x):
                leaves.append(x)
            st += [c for c in (x.right, x.left) if c]
        out, used = [root.val], {id(root)}
        for x in left_ids + leaves + right_ids[::-1]:
            if id(x) not in used and (x in leaves or not leaf(x)):
                used.add(id(x))
                out.append(x.val)
        return out
```

## Approach 1: Left edge, leaves, reversed right edge
**Idea.** Three walks. Tree traversals are taught on Days 16-17.

**Why it works.** The left edge without its leaf, then the leaves in left-to-right order, then the right edge without its leaf, reversed, visit every boundary node once in anti-clockwise order; excluding leaves from the edges prevents duplicates [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def boundaryOfBinaryTree(self, root: Optional[TreeNode]) -> List[int]:
        def leaf(n):
            return n.left is None and n.right is None
        if leaf(root):
            return [root.val]
        out = [root.val]
        n = root.left
        while n and not leaf(n):
            out.append(n.val)
            n = n.left or n.right
        st = [root]
        while st:
            x = st.pop()
            if leaf(x):
                out.append(x.val)
            if x.right:
                st.append(x.right)
            if x.left:
                st.append(x.left)
        right = []
        n = root.right
        while n and not leaf(n):
            right.append(n.val)
            n = n.right or n.left
        return out + right[::-1]
```

## Interview choice
Approach 1 [Likely]; state the rules for missing children first.
