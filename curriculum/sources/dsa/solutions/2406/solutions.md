# 2406. Divide Intervals Into Minimum Number of Groups: solutions

[LeetCode 2406](https://leetcode.com/problems/divide-intervals-into-minimum-number-of-groups/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Why the answer is the maximum overlap: intervals covering one common point must all be in different groups (necessary), and processing intervals by start while reusing any group whose last interval has ended never needs more groups than the current overlap (sufficient) [Certain].

## Brute force
**Idea.** For each interval, count the intervals that contain its left end; the maximum is the answer.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def minGroups(self, intervals: List[List[int]]) -> int:
        return max(sum(1 for l2, r2 in intervals if l2 <= l <= r2) for l, _ in intervals)
```

## Approach 1: Sorted events
**Idea.** +1 at each left end, −1 just after each right end; the sweep's maximum running sum is the answer. Sweeps are taught on Day 13.

**Why it works.** After processing every event at or before x, the running sum counts intervals with `left ≤ x < right + 1`, i.e. those covering x. Sorting −1 before +1 at equal coordinates means an interval ending at x − 1 is removed before one starting at x is added [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def minGroups(self, intervals: List[List[int]]) -> int:
        events = []
        for l, r in intervals:
            events.append((l, 1))
            events.append((r + 1, -1))
        events.sort()
        cur = best = 0
        for _, d in events:
            cur += d
            best = max(best, cur)
        return best
```

## Approach 2: Difference array over coordinates
**Idea.** Coordinates are at most 10^6: add +1 at `left` and −1 at `right + 1`, then take one prefix sum. Difference arrays are taught on Day 6.

**Why it works.** The prefix sum at x is the number of intervals covering x [Certain].

**Complexity.** Time O(n + C) with C = 10^6, space O(C) [Certain].

```python
from itertools import accumulate

class Solution:
    def minGroups(self, intervals: List[List[int]]) -> int:
        hi = max(r for _, r in intervals) + 2
        diff = [0] * hi
        for l, r in intervals:
            diff[l] += 1
            diff[r + 1] -= 1
        return max(accumulate(diff))
```

## Approach 3: Min-heap of group end times
**Idea.** Sort by left; keep a min-heap of each group's last right end; an interval joins the group that ended earliest if that end is before its left, otherwise it opens a new group. Heaps are taught on Day 18.

**Why it works.** Invariant: the heap holds one entry per group, the right end of its last interval. Reusing the earliest-ending group whenever possible is the greedy that achieves the maximum overlap; the heap size is the number of groups [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain]. It also produces an actual assignment, which the other two do not.

```python
import heapq

class Solution:
    def minGroups(self, intervals: List[List[int]]) -> int:
        ends = []
        for l, r in sorted(intervals):
            if ends and ends[0] < l:
                heapq.heapreplace(ends, r)
            else:
                heapq.heappush(ends, r)
        return len(ends)
```

## Interview choice
Approach 1 [Likely], after saying "minimum groups = maximum overlap" with both directions of the argument. Mention Approach 3 if the interviewer wants the actual grouping (it is Meeting Rooms II).
