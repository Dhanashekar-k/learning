# Vertical Order Traversal: solutions

[Vertical Order Traversal of a Binary Tree (LeetCode 987, Striver A2Z item)](https://leetcode.com/problems/vertical-order-traversal-of-a-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Scan all triples per column.

**Complexity.** Time O(n · W + n log n), space O(n) [Certain].

```python
class Solution:
    def verticalTraversal(self, root: Optional[TreeNode]) -> List[List[int]]:
        trip, st = [], [(root, 0, 0)]
        while st:
            n, c, r = st.pop()
            trip.append((c, r, n.val))
            if n.left:
                st.append((n.left, c - 1, r + 1))
            if n.right:
                st.append((n.right, c + 1, r + 1))
        cols = sorted({c for c, _, _ in trip})
        return [[v for _, _, v in sorted(t for t in trip if t[0] == c)] for c in cols]
```

## Approach 1: One sort by (column, row, value)
**Idea.** Coordinates, sort, group. Tree traversal is taught on Days 16-17.

**Why it works.** The required order is exactly the lexicographic order of (column, row, value), so one sort followed by grouping by column produces it [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def verticalTraversal(self, root: Optional[TreeNode]) -> List[List[int]]:
        trip, st = [], [(root, 0, 0)]
        while st:
            n, c, r = st.pop()
            trip.append((c, r, n.val))
            if n.left:
                st.append((n.left, c - 1, r + 1))
            if n.right:
                st.append((n.right, c + 1, r + 1))
        trip.sort()
        out, last = [], None
        for c, _, v in trip:
            if c != last:
                out.append([])
                last = c
            out[-1].append(v)
        return out
```

## Interview choice
Approach 1 [Likely].
