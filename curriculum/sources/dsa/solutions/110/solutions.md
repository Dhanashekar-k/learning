# 110. Balanced Binary Tree: solutions

[LeetCode 110](https://leetcode.com/problems/balanced-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** At every node, compute both heights from scratch and compare.

**Complexity.** Time O(n·h), space O(h) [Certain].

```python
class Solution:
    def isBalanced(self, root: Optional[TreeNode]) -> bool:
        def height(node):
            return 0 if node is None else 1 + max(height(node.left), height(node.right))

        stack = [root]
        while stack:
            node = stack.pop()
            if node:
                if abs(height(node.left) - height(node.right)) > 1:
                    return False
                stack += [node.left, node.right]
        return True
```

## Approach 1: Post-order height with −1 for "unbalanced"
**Idea.** Return the height, or −1 as soon as any subtree is unbalanced. Taught on Day 16.

**Why it works.** By induction: `h(node)` is −1 exactly when some node in its subtree violates the rule; otherwise it is the true height. A node's own rule needs only its children's true heights [Certain].

**Complexity.** Time O(n), space O(h) stack [Certain].

```python
class Solution:
    def isBalanced(self, root: Optional[TreeNode]) -> bool:
        def h(node):
            if node is None:
                return 0
            l = h(node.left)
            if l < 0:
                return -1
            r = h(node.right)
            if r < 0 or abs(l - r) > 1:
                return -1
            return 1 + max(l, r)

        return h(root) >= 0
```

## Approach 2: Iterative post-order with a height map
**Idea.** Process nodes children-first with an explicit stack, storing heights; fail at the first violation.

**Why it works.** Same check at every node, in an order where both children are done first [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. No recursion depth limit.

```python
class Solution:
    def isBalanced(self, root: Optional[TreeNode]) -> bool:
        height = {None: 0}
        stack = [(root, False)]
        while stack:
            node, done = stack.pop()
            if node is None:
                continue
            if done:
                l, r = height[node.left], height[node.right]
                if abs(l - r) > 1:
                    return False
                height[node] = 1 + max(l, r)
            else:
                stack += [(node, True), (node.right, False), (node.left, False)]
        return True
```

## Interview choice
Approach 1 [Likely]; explain why the naive version is O(n·h) and how returning −1 removes the repeated work.
