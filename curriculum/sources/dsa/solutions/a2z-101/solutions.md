# Construct a BST from a preorder traversal: solutions

[Construct Binary Search Tree from Preorder Traversal (LeetCode 1008, Striver A2Z item)](https://leetcode.com/problems/construct-binary-search-tree-from-preorder-traversal/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Insert one by one.

**Complexity.** Time O(n^2) worst case, space O(n) [Certain].

```python
class Solution:
    def bstFromPreorder(self, preorder: List[int]) -> Optional[TreeNode]:
        root = TreeNode(preorder[0])
        for v in preorder[1:]:
            cur = root
            while True:
                if v < cur.val:
                    if cur.left is None:
                        cur.left = TreeNode(v)
                        break
                    cur = cur.left
                else:
                    if cur.right is None:
                        cur.right = TreeNode(v)
                        break
                    cur = cur.right
        return root
```

## Approach 1: Recursive build with an upper bound
**Idea.** Consume preorder in order, stopping at values that belong elsewhere.

**Why it works.** In preorder a node is followed by its left subtree (values below it) and then its right subtree (values below the ancestor bound); the bound tells each call where its subtree ends, so every value is consumed exactly once [Certain].

**Complexity.** Time O(n), space O(h) recursion [Certain].

```python
class Solution:
    def bstFromPreorder(self, preorder: List[int]) -> Optional[TreeNode]:
        i = 0

        def build(bound):
            nonlocal i
            if i == len(preorder) or preorder[i] > bound:
                return None
            node = TreeNode(preorder[i])
            i += 1
            node.left = build(node.val)
            node.right = build(bound)
            return node

        return build(float("inf"))
```

## Interview choice
Approach 1 [Likely].
