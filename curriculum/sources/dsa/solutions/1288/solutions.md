# 1288. Remove Covered Intervals: solutions

[LeetCode 1288](https://leetcode.com/problems/remove-covered-intervals/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Keep each interval unless another one covers it.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def removeCoveredIntervals(self, intervals: List[List[int]]) -> int:
        count = 0
        for i, (a, b) in enumerate(intervals):
            covered = any(j != i and c <= a and b <= d for j, (c, d) in enumerate(intervals))
            count += not covered
        return count
```

## Approach 1: Sort by start, longer first; track the furthest end
**Idea.** After sorting by `(start, −end)`, an interval survives exactly when it reaches beyond everything before it. Sorting is taught on Day 13.

**Why it works.** Every interval before x in this order starts no later than x (and, at equal starts, ends no earlier). So x is covered by some earlier interval exactly when the largest earlier end is at least x's end. No later interval can cover x unless it has the same start and a larger end, and those were placed earlier by the tie-break [Certain].

**Complexity.** Time O(n log n), space O(n) for the sort [Certain].

```python
class Solution:
    def removeCoveredIntervals(self, intervals: List[List[int]]) -> int:
        count, reach = 0, -1
        for l, r in sorted(intervals, key=lambda iv: (iv[0], -iv[1])):
            if r > reach:
                count += 1
                reach = r
        return count
```

## Approach 2: Sort by start only, handle ties with the previous start
**Idea.** Sort by `(start, end)`; keep the current survivor's `[pl, pr]`. A new `[l, r]` with `r ≤ pr` is covered; with `l == pl` (same start, longer) it covers the survivor instead, which is replaced without counting a new one.

**Why it works.** With equal starts in increasing end order, each later interval covers the earlier ones, so a run of equal starts contributes exactly one survivor (the longest, unless covered by something earlier) [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain]. Shows the tie handling explicitly; Approach 1 is cleaner.

```python
class Solution:
    def removeCoveredIntervals(self, intervals: List[List[int]]) -> int:
        count, pl, pr = 0, -1, -1
        for l, r in sorted(intervals):
            if r <= pr:
                continue
            if l == pl:
                pr = r
                continue
            count += 1
            pl, pr = l, r
        return count
```

## Interview choice
Approach 1 [Likely]; say why the tie-break `−end` is needed with the equal-start example.
