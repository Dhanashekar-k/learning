# 1038. Binary Search Tree to Greater Sum Tree: solutions

[LeetCode 1038](https://leetcode.com/problems/binary-search-tree-to-greater-sum-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each node, sum all original values at least as large.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def bstToGst(self, root: TreeNode) -> TreeNode:
        nodes, stack = [], [root]
        while stack:
            x = stack.pop()
            if x:
                nodes.append(x)
                stack += [x.left, x.right]
        vals = [x.val for x in nodes]
        for x, v in zip(nodes, vals):
            x.val = sum(w for w in vals if w >= v)
        return root
```

## Approach 1: Reverse in-order with a running total (iterative)
**Idea.** Visit right, node, left with a stack, accumulating. Taught on Day 17.

**Why it works.** Reverse in-order visits a BST's values in decreasing order, so when a node is visited the total holds exactly the sum of larger values [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def bstToGst(self, root: TreeNode) -> TreeNode:
        total, stack, node = 0, [], root
        while stack or node:
            while node:
                stack.append(node)
                node = node.right
            node = stack.pop()
            total += node.val
            node.val = total
            node = node.left
        return root
```

## Approach 2: Reverse in-order, recursive
**Idea.** The same order with recursion.

**Why it works.** Same invariant as Approach 1 [Certain].

**Complexity.** Time O(n), space O(h) stack [Certain].

```python
class Solution:
    def bstToGst(self, root: TreeNode) -> TreeNode:
        total = 0

        def visit(node):
            nonlocal total
            if node:
                visit(node.right)
                total += node.val
                node.val = total
                visit(node.left)

        visit(root)
        return root
```

## Approach 3: Morris traversal (O(1) extra space)
**Idea.** Thread each node's in-order predecessor (here: the leftmost node of its right subtree, since the order is reversed) back to it, so the walk can return without a stack; remove the thread on the second visit.

**Why it works.** The temporary links make the traversal visit nodes in reverse in-order using only the tree's own pointers, and every thread is removed, restoring the original shape [Certain].

**Complexity.** Time O(n) (each edge walked a constant number of times), space O(1) [Certain]. A follow-up answer when stack space is not allowed.

```python
class Solution:
    def bstToGst(self, root: TreeNode) -> TreeNode:
        total, node = 0, root
        while node:
            if node.right is None:
                total += node.val
                node.val = total
                node = node.left
            else:
                succ = node.right
                while succ.left and succ.left is not node:
                    succ = succ.left
                if succ.left is None:
                    succ.left = node
                    node = node.right
                else:
                    succ.left = None
                    total += node.val
                    node.val = total
                    node = node.left
        return root
```

## Interview choice
Approach 2 or 1 [Likely]; mention Morris only if asked for O(1) space.
