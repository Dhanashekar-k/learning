# 968. Binary Tree Cameras: solutions

[LeetCode 968](https://leetcode.com/problems/binary-tree-cameras/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Subsets of nodes by increasing size.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
from itertools import combinations

class Solution:
    def minCameraCover(self, root: Optional[TreeNode]) -> int:
        nodes, parent = [], {}
        stack = [root]
        while stack:
            x = stack.pop()
            nodes.append(x)
            for c in (x.left, x.right):
                if c:
                    parent[c] = x
                    stack.append(c)
        n = len(nodes)
        for k in range(1, n + 1):
            for cams in combinations(nodes, k):
                covered = set()
                for c in cams:
                    covered.add(c)
                    if c in parent:
                        covered.add(parent[c])
                    covered.update(ch for ch in (c.left, c.right) if ch)
                if len(covered) == n:
                    return k
        return n
```

## Approach 1: Greedy post-order with three states
**Idea.** Put a camera only where a child would otherwise stay uncovered. Greedy is taught on Day 32, tree DP on Day 44.

**Why it works.** Exchange argument: for an uncovered leaf, a camera at its parent covers everything a camera at the leaf would, plus more. Processing bottom-up, a node gets a camera exactly when some child cannot be covered otherwise, which is forced; a node left uncovered is deferred to its parent, which is never worse than covering it from below [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def minCameraCover(self, root: Optional[TreeNode]) -> int:
        cams = 0

        def go(node):
            nonlocal cams
            if node is None:
                return 1
            l, r = go(node.left), go(node.right)
            if l == 0 or r == 0:
                cams += 1
                return 2
            if l == 2 or r == 2:
                return 1
            return 0

        if go(root) == 0:
            cams += 1
        return cams
```

## Approach 2: Exact DP with three costs per node
**Idea.** For each node compute: a = min cameras if the node has a camera; b = min if covered without a camera; c = min if not covered but every descendant is. Tree DP is taught on Day 44.

**Why it works.** Each state is defined by the node's role, and the children's allowed states follow: with a camera, children may be in any state; covered without a camera, at least one child has a camera and the rest are covered; uncovered, both children are covered without camera. The answer is min(a, b) at the root [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def minCameraCover(self, root: Optional[TreeNode]) -> int:
        INF = float("inf")

        def go(node):
            if node is None:
                return INF, 0, 0              # no camera possible, counts as covered, harmless as uncovered
            la, lb, lc = go(node.left)
            ra, rb, rc = go(node.right)
            a = 1 + min(la, lb, lc) + min(ra, rb, rc)
            b = min(la + min(ra, rb), ra + min(la, lb))
            c = lb + rb
            return a, b, c

        a, b, _ = go(root)
        return min(a, b)
```

## Interview choice
Approach 1 [Likely]; state the leaf-parent exchange argument.
