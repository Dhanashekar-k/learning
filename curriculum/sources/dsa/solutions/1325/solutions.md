# 1325. Delete Leaves With a Given Value: solutions

[LeetCode 1325](https://leetcode.com/problems/delete-leaves-with-a-given-value/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Delete all current target leaves; repeat until a pass changes nothing.

**Complexity.** Time O(n·h), space O(h) [Certain].

```python
class Solution:
    def removeLeafNodes(self, root: Optional[TreeNode], target: int) -> Optional[TreeNode]:
        def is_target_leaf(x):
            return x is not None and x.left is None and x.right is None and x.val == target

        while True:
            if is_target_leaf(root):
                root = None
            changed, stack = False, [root]
            while stack:
                node = stack.pop()
                if node is None:
                    continue
                if is_target_leaf(node.left):
                    node.left, changed = None, True
                if is_target_leaf(node.right):
                    node.right, changed = None, True
                stack += [node.left, node.right]
            if not changed and not is_target_leaf(root):
                return root
```

## Approach 1: Post-order recursion
**Idea.** Clean both children first, then decide about the node. Taught on Day 16.

**Why it works.** By induction: after the two recursive calls, both subtrees are exactly what repeated deletion would leave. The node is deleted by repeated deletion exactly when it ends up a leaf with the target value, which is what is checked [Certain].

**Complexity.** Time O(n), space O(h) stack [Certain].

```python
class Solution:
    def removeLeafNodes(self, root: Optional[TreeNode], target: int) -> Optional[TreeNode]:
        if root is None:
            return None
        root.left = self.removeLeafNodes(root.left, target)
        root.right = self.removeLeafNodes(root.right, target)
        if root.left is None and root.right is None and root.val == target:
            return None
        return root
```

## Approach 2: Iterative post-order with parent links
**Idea.** Visit nodes children-first using an explicit stack; when a node becomes a target leaf, unlink it from its parent.

**Why it works.** Post-order guarantees both children were already processed (and possibly removed) when the node is examined, as in Approach 1 [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. No recursion limit.

```python
class Solution:
    def removeLeafNodes(self, root: Optional[TreeNode], target: int) -> Optional[TreeNode]:
        dummy = TreeNode(0, root)
        stack = [(root, dummy, "left", False)]
        while stack:
            node, parent, side, done = stack.pop()
            if node is None:
                continue
            if done:
                if node.left is None and node.right is None and node.val == target:
                    setattr(parent, side, None)
            else:
                stack.append((node, parent, side, True))
                stack.append((node.right, node, "right", False))
                stack.append((node.left, node, "left", False))
        return dummy.left
```

## Interview choice
Approach 1 [Likely]: four lines, and the induction argument is short.
