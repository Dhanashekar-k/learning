# 450. Delete Node in a BST: solutions

[LeetCode 450](https://leetcode.com/problems/delete-node-in-a-bst/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Any valid BST holding the remaining values is accepted; the checker validates the BST order and the values.

## Brute force
**Idea.** Rebuild a balanced BST from the remaining sorted values.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def deleteNode(self, root: Optional[TreeNode], key: int) -> Optional[TreeNode]:
        vals, st, cur = [], [], root
        while cur or st:
            while cur:
                st.append(cur)
                cur = cur.left
            cur = st.pop()
            if cur.val != key:
                vals.append(cur.val)
            cur = cur.right

        def build(lo, hi):
            if lo > hi:
                return None
            mid = (lo + hi) // 2
            return TreeNode(vals[mid], build(lo, mid - 1), build(mid + 1, hi))

        return build(0, len(vals) - 1)
```

## Approach 1: Search, then splice with the inorder successor
**Idea.** The three classic cases. BSTs are taught on Day 17.

**Why it works.** Removing a node with at most one child and lifting that child keeps every ordering relation. For two children, the right subtree's minimum is larger than everything on the left and smaller than everything else on the right, so it can take the node's place; deleting it from the right subtree is the one-child case [Certain].

**Complexity.** Time O(h), space O(h) recursion [Certain].

```python
class Solution:
    def deleteNode(self, root: Optional[TreeNode], key: int) -> Optional[TreeNode]:
        if root is None:
            return None
        if key < root.val:
            root.left = self.deleteNode(root.left, key)
        elif key > root.val:
            root.right = self.deleteNode(root.right, key)
        else:
            if root.left is None:
                return root.right
            if root.right is None:
                return root.left
            succ = root.right
            while succ.left:
                succ = succ.left
            root.val = succ.val
            root.right = self.deleteNode(root.right, succ.val)
        return root
```

## Interview choice
Approach 1 [Likely].
