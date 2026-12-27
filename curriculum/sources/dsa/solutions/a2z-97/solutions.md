# Correct BST with two nodes swapped: solutions

[Recover Binary Search Tree (LeetCode 99, Striver A2Z item)](https://leetcode.com/problems/recover-binary-search-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker returns the serialised tree after the call.

## Brute force
**Idea.** Sort inorder values and write them back.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def recoverTree(self, root: Optional[TreeNode]) -> None:
        nodes, st, cur = [], [], root
        while cur or st:
            while cur:
                st.append(cur)
                cur = cur.left
            cur = st.pop()
            nodes.append(cur)
            cur = cur.right
        for node, v in zip(nodes, sorted(n.val for n in nodes)):
            node.val = v
```

## Approach 1: Find the inversions during inorder
**Idea.** Track first and second while walking. BSTs are taught on Day 17.

**Why it works.** In a sorted sequence with two values swapped, the larger misplaced value starts the first descent and the smaller one ends the last descent (one descent if they were adjacent); swapping those two restores the order [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def recoverTree(self, root: Optional[TreeNode]) -> None:
        first = second = prev = None
        st, cur = [], root
        while cur or st:
            while cur:
                st.append(cur)
                cur = cur.left
            cur = st.pop()
            if prev and prev.val > cur.val:
                if first is None:
                    first = prev
                second = cur
            prev = cur
            cur = cur.right
        first.val, second.val = second.val, first.val
```

## Interview choice
Approach 1 [Likely]; mention Morris traversal for O(1) space.
