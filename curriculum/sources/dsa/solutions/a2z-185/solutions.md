# Children Sum Property in Binary Tree: solutions

[Children Sum Parent (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/children-sum-parent/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Level-order list, then check each node's children.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def isSumProperty(self, root: Optional[TreeNode]) -> bool:
        nodes, i = [root], 0
        while i < len(nodes):
            x = nodes[i]
            nodes += [c for c in (x.left, x.right) if c]
            i += 1
        for x in nodes:
            if x.left or x.right:
                if x.val != (x.left.val if x.left else 0) + (x.right.val if x.right else 0):
                    return False
        return True
```

## Approach 1: Iterative traversal with a local check
**Idea.** Check each node against its children. Taught on Day 16.

**Why it works.** The property is local to each node and its children, so checking every node once decides it [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def isSumProperty(self, root: Optional[TreeNode]) -> bool:
        st = [root]
        while st:
            x = st.pop()
            if x.left or x.right:
                s = (x.left.val if x.left else 0) + (x.right.val if x.right else 0)
                if s != x.val:
                    return False
            st += [c for c in (x.left, x.right) if c]
        return True
```

## Interview choice
Approach 1 [Likely].
