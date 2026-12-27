# 100. Same Tree: solutions

[LeetCode 100](https://leetcode.com/problems/same-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Serialise both trees in preorder with a marker for every missing child; compare.

**Complexity.** Time O(n + m), space O(n + m) [Certain].

```python
class Solution:
    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        def ser(node, out):
            if node is None:
                out.append("#")
                return out
            out.append(node.val)
            ser(node.left, out)
            ser(node.right, out)
            return out

        return ser(p, []) == ser(q, [])
```

## Approach 1: Recursive simultaneous DFS
**Idea.** Compare roots, then recurse on left pairs and right pairs. Taught on Day 15.

**Why it works.** By induction on the smaller tree: equal trees have equal roots and equal subtrees, and conversely; `and` stops at the first difference [Certain].

**Complexity.** Time O(min(n, m)), space O(h) stack [Certain].

```python
class Solution:
    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        if p is None and q is None:
            return True
        if p is None or q is None or p.val != q.val:
            return False
        return self.isSameTree(p.left, q.left) and self.isSameTree(p.right, q.right)
```

## Approach 2: Iterative with a queue of pairs
**Idea.** Push `(p, q)`; pop a pair, compare, push the two child pairs. Queues are used for BFS on Day 17.

**Why it works.** Every corresponding pair of positions is compared exactly once, and a mismatch in presence or value returns False [Certain].

**Complexity.** Time O(min(n, m)), space O(w) [Certain].

```python
from collections import deque

class Solution:
    def isSameTree(self, p: Optional[TreeNode], q: Optional[TreeNode]) -> bool:
        pairs = deque([(p, q)])
        while pairs:
            a, b = pairs.popleft()
            if a is None and b is None:
                continue
            if a is None or b is None or a.val != b.val:
                return False
            pairs.append((a.left, b.left))
            pairs.append((a.right, b.right))
        return True
```

## Interview choice
Approach 1 [Likely]. This exact helper is reused in Subtree of Another Tree (Day 21).
