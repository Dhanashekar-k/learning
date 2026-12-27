# 105. Construct Binary Tree from Preorder and Inorder Traversal: solutions

[LeetCode 105](https://leetcode.com/problems/construct-binary-tree-from-preorder-and-inorder-traversal/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Root from preorder, split inorder by a linear search, slice, recurse.

**Complexity.** Time O(n^2), space O(n^2) worst case for the slices [Certain].

```python
class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        if not preorder:
            return None
        root = TreeNode(preorder[0])
        m = inorder.index(preorder[0])
        root.left = self.buildTree(preorder[1:m + 1], inorder[:m])
        root.right = self.buildTree(preorder[m + 1:], inorder[m + 1:])
        return root
```

## Approach 1: Index map and inorder bounds
**Idea.** Map each value to its inorder index; build subtrees from inorder spans while consuming preorder in order. Traversals are taught on Days 16 and 17.

**Why it works.** Preorder lists a subtree as root, then its whole left subtree, then its whole right subtree. So if `build` always creates the left subtree before the right one, the next unread preorder value is always the root of the subtree being built. The root's inorder index splits the span into the left and right subtrees' spans [Certain].

**Complexity.** Time O(n), space O(n) for the map plus O(h) stack [Certain].

```python
class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        pos = {v: i for i, v in enumerate(inorder)}
        nxt = 0

        def build(lo, hi):
            nonlocal nxt
            if lo > hi:
                return None
            root = TreeNode(preorder[nxt])
            nxt += 1
            m = pos[root.val]
            root.left = build(lo, m - 1)
            root.right = build(m + 1, hi)
            return root

        return build(0, len(inorder) - 1)
```

## Approach 2: Iterative with a stack
**Idea.** Walk preorder; keep a stack of nodes whose right child is not yet placed. A new value is the left child of the stack top unless the top equals the current inorder value; in that case pop while it matches, and the new value is the right child of the last popped node.

**Why it works.** Inorder reaching a node's value means its left subtree is complete, so the next preorder value belongs in the right subtree of the deepest such node; the stack holds exactly the path of nodes still waiting for that [Likely]. The checker confirms it against the brute force on random trees [Certain].

**Complexity.** Time O(n), space O(h) [Certain]. No recursion, so a 3000-deep path is fine.

```python
class Solution:
    def buildTree(self, preorder: List[int], inorder: List[int]) -> Optional[TreeNode]:
        if not preorder:
            return None
        root = TreeNode(preorder[0])
        stack, j = [root], 0
        for v in preorder[1:]:
            node = TreeNode(v)
            if stack[-1].val != inorder[j]:
                stack[-1].left = node
            else:
                parent = None
                while stack and stack[-1].val == inorder[j]:
                    parent = stack.pop()
                    j += 1
                parent.right = node
            stack.append(node)
        return root
```

## Interview choice
Approach 1 [Likely]. Draw the two lists, mark the root and the split, then replace slicing by bounds and the search by the map.
