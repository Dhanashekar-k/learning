# Maximum Width of BT: solutions

[Maximum Width of Binary Tree (LeetCode 662, Striver A2Z item)](https://leetcode.com/problems/maximum-width-of-binary-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Level lists with placeholders.

**Complexity.** Time and space exponential in the height in the worst case [Certain].

```python
class Solution:
    def widthOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        best, level = 0, [root]
        while any(level):
            idx = [i for i, n in enumerate(level) if n]
            best = max(best, idx[-1] - idx[0] + 1)
            level = [c for n in level[idx[0]:idx[-1] + 1] for c in ((n.left, n.right) if n else (None, None))]
        return best
```

## Approach 1: BFS with normalised positional indices
**Idea.** Complete-tree indices per node. BFS is taught on Day 17.

**Why it works.** In a complete tree the children of position i are 2i and 2i + 1, so positions measure the gaps exactly; shifting a level's indices by the same amount does not change differences [Certain].

**Complexity.** Time O(n), space O(width) [Certain].

```python
from collections import deque

class Solution:
    def widthOfBinaryTree(self, root: Optional[TreeNode]) -> int:
        best, q = 0, deque([(root, 0)])
        while q:
            first = q[0][1]
            last = q[-1][1]
            best = max(best, last - first + 1)
            for _ in range(len(q)):
                n, i = q.popleft()
                i -= first
                if n.left:
                    q.append((n.left, 2 * i))
                if n.right:
                    q.append((n.right, 2 * i + 1))
        return best
```

## Interview choice
Approach 1 [Likely].
