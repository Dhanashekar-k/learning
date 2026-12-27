# Bottom view of BT: solutions

[Bottom View of Binary Tree (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/bottom-view-of-binary-tree/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Per column, the largest (row, BFS index).

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def bottomView(self, root: Optional[TreeNode]) -> List[int]:
        best, q, k = {}, deque([(root, 0, 0)]), 0
        while q:
            n, c, r = q.popleft()
            if c not in best or (r, k) > best[c][:2]:
                best[c] = (r, k, n.val)
            k += 1
            if n.left:
                q.append((n.left, c - 1, r + 1))
            if n.right:
                q.append((n.right, c + 1, r + 1))
        return [best[c][2] for c in sorted(best)]
```

## Approach 1: BFS, last node per column
**Idea.** Overwrite during level order. BFS is taught on Day 17.

**Why it works.** BFS order is (row, left to right), so the last write in a column comes from its deepest row, and among ties from the later node [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import deque

class Solution:
    def bottomView(self, root: Optional[TreeNode]) -> List[int]:
        last, q = {}, deque([(root, 0)])
        lo = hi = 0
        while q:
            n, c = q.popleft()
            last[c] = n.val
            lo, hi = min(lo, c), max(hi, c)
            if n.left:
                q.append((n.left, c - 1))
            if n.right:
                q.append((n.right, c + 1))
        return [last[c] for c in range(lo, hi + 1)]
```

## Interview choice
Approach 1 [Likely]; confirm the tie rule.
