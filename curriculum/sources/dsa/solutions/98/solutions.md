# 98. Validate Binary Search Tree: solutions

[LeetCode 98](https://leetcode.com/problems/validate-binary-search-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For every node, check every value in its two subtrees.

**Complexity.** Time O(n·h), space O(h) [Certain].

```python
class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        def values(node):
            out, stack = [], [node]
            while stack:
                x = stack.pop()
                if x:
                    out.append(x.val)
                    stack += [x.left, x.right]
            return out

        stack = [root]
        while stack:
            node = stack.pop()
            if node:
                if any(v >= node.val for v in values(node.left)):
                    return False
                if any(v <= node.val for v in values(node.right)):
                    return False
                stack += [node.left, node.right]
        return True
```

## Approach 1: DFS with an open interval
**Idea.** Carry the allowed interval down the tree. Taught on Day 17.

**Why it works.** The BST property says each node lies strictly between its nearest "left-turn" ancestor and its nearest "right-turn" ancestor; the carried `(low, high)` is exactly that pair, so every constraint is checked once [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        stack = [(root, float("-inf"), float("inf"))]
        while stack:
            node, low, high = stack.pop()
            if node is None:
                continue
            if not low < node.val < high:
                return False
            stack.append((node.left, low, node.val))
            stack.append((node.right, node.val, high))
        return True
```

## Approach 2: In-order traversal must strictly increase
**Idea.** Walk the tree in order with an explicit stack; every value must exceed the previous one.

**Why it works.** A binary tree is a BST (with distinct values) exactly when its in-order sequence is strictly increasing [Certain].

**Complexity.** Time O(n), space O(h); it can stop at the first violation [Certain].

```python
class Solution:
    def isValidBST(self, root: Optional[TreeNode]) -> bool:
        stack, node, prev = [], root, None
        while stack or node:
            while node:
                stack.append(node)
                node = node.left
            node = stack.pop()
            if prev is not None and node.val <= prev:
                return False
            prev = node.val
            node = node.right
        return True
```

## Interview choice
Approach 1 [Likely]; it states the property directly. Mention Approach 2 as the equivalent in-order view, and say why ±infinity (or None) beats integer sentinels.
