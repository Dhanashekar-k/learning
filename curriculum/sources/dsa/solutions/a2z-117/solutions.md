# Count total nodes in a complete BT: solutions

[Count Complete Tree Nodes (LeetCode 222, Striver A2Z item)](https://leetcode.com/problems/count-complete-tree-nodes/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Count all nodes.

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def countNodes(self, root: Optional[TreeNode]) -> int:
        st, n = [root], 0
        while st:
            x = st.pop()
            if x:
                n += 1
                st += [x.left, x.right]
        return n
```

## Approach 1: Spine heights and perfect subtrees
**Idea.** Shortcut perfect subtrees.

**Why it works.** If the leftmost and rightmost paths have the same length h, completeness makes the tree perfect, so it has 2^h − 1 nodes. Otherwise the last level is partially filled, and at least one child subtree is perfect, so each level of recursion does one O(log n) spine measurement and recurses into one non-trivial child: O(log^2 n) [Certain].

**Complexity.** Time O(log^2 n), space O(log n) [Certain].

```python
class Solution:
    def countNodes(self, root: Optional[TreeNode]) -> int:
        if root is None:
            return 0
        hl, n = 0, root
        while n:
            hl, n = hl + 1, n.left
        hr, n = 0, root
        while n:
            hr, n = hr + 1, n.right
        if hl == hr:
            return (1 << hl) - 1
        return 1 + self.countNodes(root.left) + self.countNodes(root.right)
```

## Interview choice
Approach 1 [Likely].
