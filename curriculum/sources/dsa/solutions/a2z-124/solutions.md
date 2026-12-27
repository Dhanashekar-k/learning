# Top View of BT: solutions

[Top View of Binary Tree (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/top-view-of-binary-tree/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Per column, the smallest (row, BFS index).

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def topView(self, root: Optional[TreeNode]) -> List[int]:
        cand, q, k = [], deque([(root, 0, 0)]), 0
        while q:
            n, c, r = q.popleft()
            cand.append((c, r, k, n.val))
            k += 1
            if n.left:
                q.append((n.left, c - 1, r + 1))
            if n.right:
                q.append((n.right, c + 1, r + 1))
        best = {}
        for c, r, k, v in cand:
            if c not in best or (r, k) < best[c][:2]:
                best[c] = (r, k, v)
        return [best[c][2] for c in sorted(best)]
```

## Approach 1: BFS, first node per column
**Idea.** Level order already gives the right priority. BFS is taught on Day 17.

**Why it works.** BFS visits nodes by increasing row and, within a row, left to right, so the first node seen in a column is the topmost (and leftmost among ties) [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def topView(self, root: Optional[TreeNode]) -> List[int]:
        first, q = {}, deque([(root, 0)])
        lo = hi = 0
        while q:
            n, c = q.popleft()
            if c not in first:
                first[c] = n.val
                lo, hi = min(lo, c), max(hi, c)
            if n.left:
                q.append((n.left, c - 1))
            if n.right:
                q.append((n.right, c + 1))
        return [first[c] for c in range(lo, hi + 1)]
```

## Interview choice
Approach 1 [Likely].
