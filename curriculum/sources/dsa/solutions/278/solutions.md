# 278. First Bad Version: solutions

[LeetCode 278](https://leetcode.com/problems/first-bad-version/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker defines `isBadVersion(v)` as `v >= bad` for each test and calls `firstBadVersion(n)`.

## Brute force
**Idea.** Linear scan of versions.

**Complexity.** Time O(n) calls, space O(1) [Certain].

```python
class Solution:
    def firstBadVersion(self, n: int) -> int:
        v = 1
        while not isBadVersion(v):
            v += 1
        return v
```

## Approach 1: Binary search for the first true
**Idea.** Boundary search on a monotone predicate. Taught on Day 10.

**Why it works.** isBadVersion is false then true; the loop keeps the first true inside [lo, hi] and shrinks the range every step [Certain].

**Complexity.** Time O(log n) calls, space O(1) [Certain].

```python
class Solution:
    def firstBadVersion(self, n: int) -> int:
        lo, hi = 1, n
        while lo < hi:
            mid = (lo + hi) // 2
            if isBadVersion(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Interview choice
Approach 1 [Likely].
