# 1026. Maximum Difference Between Node and Ancestor: solutions

[LeetCode 1026](https://leetcode.com/problems/maximum-difference-between-node-and-ancestor/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For every node, compare it with every descendant.

**Complexity.** Time O(n·h), space O(h) [Certain].

```python
class Solution:
    def maxAncestorDiff(self, root: Optional[TreeNode]) -> int:
        best, outer = 0, [root]
        while outer:
            a = outer.pop()
            if a is None:
                continue
            inner = [a.left, a.right]
            while inner:
                b = inner.pop()
                if b:
                    best = max(best, abs(a.val - b.val))
                    inner += [b.left, b.right]
            outer += [a.left, a.right]
        return best
```

## Approach 1: DFS carrying the path minimum and maximum
**Idea.** Pass down the smallest and largest values seen on the root path. Taught on Day 16.

**Why it works.** For a node b, the largest `|a − b|` over its ancestors a is `max(hi − b, b − lo)`, and taking `hi − lo` with b included covers both. Every ancestor-descendant pair is considered at the descendant [Certain].

**Complexity.** Time O(n), space O(h) [Certain].

```python
class Solution:
    def maxAncestorDiff(self, root: Optional[TreeNode]) -> int:
        best, stack = 0, [(root, root.val, root.val)]
        while stack:
            x, lo, hi = stack.pop()
            lo, hi = min(lo, x.val), max(hi, x.val)
            best = max(best, hi - lo)
            for c in (x.left, x.right):
                if c:
                    stack.append((c, lo, hi))
        return best
```

## Approach 2: Post-order returning subtree minimum and maximum
**Idea.** Each subtree reports its min and max; a node compares itself with both of each child's extremes.

**Why it works.** The best partner of node a among its descendants is the minimum or maximum of its subtree (excluding a) [Certain].

**Complexity.** Time O(n), space O(h) stack [Certain].

```python
class Solution:
    def maxAncestorDiff(self, root: Optional[TreeNode]) -> int:
        best = 0

        def walk(x):
            nonlocal best
            lo = hi = x.val
            for c in (x.left, x.right):
                if c:
                    clo, chi = walk(c)
                    best = max(best, abs(x.val - clo), abs(x.val - chi))
                    lo, hi = min(lo, clo), max(hi, chi)
            return lo, hi

        walk(root)
        return best
```

## Interview choice
Approach 1 [Likely]: top-down state is the simplest form here.
