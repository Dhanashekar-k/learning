# 57. Insert Interval: solutions

[LeetCode 57](https://leetcode.com/problems/insert-interval/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Append, sort, merge.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def insert(self, intervals: List[List[int]], newInterval: List[int]) -> List[List[int]]:
        out = []
        for s, e in sorted(intervals + [newInterval]):
            if out and s <= out[-1][1]:
                out[-1][1] = max(out[-1][1], e)
            else:
                out.append([s, e])
        return out
```

## Approach 1: Three-run linear scan
**Idea.** Copy what ends before, absorb what overlaps, copy what starts after. Taught on Day 13.

**Why it works.** Since the input is sorted and disjoint, the intervals ending before `s` form a prefix and those starting after the (widened) `e` form a suffix. Each absorbed interval starts at or before the current `e`, so it overlaps or touches the growing interval; the first interval that starts after `e` cannot touch anything absorbed later, because later ones start even further right [Certain].

**Complexity.** Time O(n), space O(n) for the output [Certain].

```python
class Solution:
    def insert(self, intervals: List[List[int]], newInterval: List[int]) -> List[List[int]]:
        s, e = newInterval
        out, i, n = [], 0, len(intervals)
        while i < n and intervals[i][1] < s:
            out.append(intervals[i])
            i += 1
        while i < n and intervals[i][0] <= e:
            s = min(s, intervals[i][0])
            e = max(e, intervals[i][1])
            i += 1
        out.append([s, e])
        out.extend(intervals[i:])
        return out
```

## Approach 2: Binary search for the overlapping range, then splice
**Idea.** Because the intervals are sorted and disjoint, both starts and ends are sorted. The first interval that may overlap is the first with `end ≥ s`; the last is the last with `start ≤ e`. Find both with `bisect`, merge that slice into one interval, and splice. Binary search is taught on Day 10.

**Why it works.** Intervals left of `L` end before `s` and those from `R` on start after `e`, so exactly the slice `[L, R)` touches the new interval [Certain].

**Complexity.** Time O(log n) to locate plus O(n) to build the output list, space O(n) [Certain]. Useful when the list is a mutable structure where the splice is cheap.

```python
from bisect import bisect_left, bisect_right

class Solution:
    def insert(self, intervals: List[List[int]], newInterval: List[int]) -> List[List[int]]:
        s, e = newInterval
        lo = bisect_left(intervals, s, key=lambda iv: iv[1])
        hi = bisect_right(intervals, e, key=lambda iv: iv[0])
        if lo < hi:
            s = min(s, intervals[lo][0])
            e = max(e, intervals[hi - 1][1])
        return intervals[:lo] + [[s, e]] + intervals[hi:]
```

## Interview choice
Approach 1 [Likely]: three while loops with the right comparisons. Mention Approach 2 if asked about many inserts into a large sorted structure.
