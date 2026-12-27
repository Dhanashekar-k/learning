# 435. Non-overlapping Intervals: solutions

[LeetCode 435](https://leetcode.com/problems/non-overlapping-intervals/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every subset to keep; the largest pairwise non-overlapping one gives the answer.

**Complexity.** Time O(2^n · n log n), space O(n) [Certain].

```python
class Solution:
    def eraseOverlapIntervals(self, intervals: List[List[int]]) -> int:
        n = len(intervals)
        best = 0
        for mask in range(1 << n):
            chosen = sorted(intervals[i] for i in range(n) if mask >> i & 1)
            if all(chosen[i][1] <= chosen[i + 1][0] for i in range(len(chosen) - 1)):
                best = max(best, len(chosen))
        return n - best
```

## Approach 1: Greedy by earliest end
**Idea.** Sort by end; keep each interval that starts at or after the last kept end. Taught on Day 13 (greedy proofs on Day 32).

**Why it works.** Exchange argument: let g be the earliest-ending interval. Any optimal set's first interval ends no earlier than g, so replacing it with g keeps the set valid and the same size. Repeating the argument on the intervals that start at or after g's end shows the greedy set is maximum [Certain].

**Complexity.** Time O(n log n), space O(n) for the sort [Certain].

```python
class Solution:
    def eraseOverlapIntervals(self, intervals: List[List[int]]) -> int:
        kept, last = 0, float("-inf")
        for s, e in sorted(intervals, key=lambda x: x[1]):
            if s >= last:
                kept += 1
                last = e
        return len(intervals) - kept
```

## Approach 2: Sort by start, drop the one that ends later
**Idea.** Sort by start; on an overlap with the last kept interval, count a removal and keep whichever of the two ends earlier.

**Why it works.** Among two overlapping intervals one must go; keeping the one that ends earlier leaves at least as much room for later intervals, the same exchange argument as Approach 1 [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def eraseOverlapIntervals(self, intervals: List[List[int]]) -> int:
        removed = 0
        last_end = float("-inf")
        for s, e in sorted(intervals):
            if s >= last_end:
                last_end = e
            else:
                removed += 1
                last_end = min(last_end, e)
        return removed
```

## Approach 3: Dynamic programming over intervals sorted by end
**Idea.** `best[i]` = the largest compatible set ending with interval i = 1 + max `best[j]` over earlier j that end by i's start; with binary search over ends this is the weighted-interval-scheduling recurrence. Dynamic programming is taught on Day 29.

**Why it works.** The last interval of an optimal set ending at i is preceded by an optimal set among intervals ending by its start [Certain].

**Complexity.** As written with a running maximum and binary search: time O(n log n), space O(n) [Certain]. It solves the weighted version too, which greedy cannot.

```python
from bisect import bisect_right

class Solution:
    def eraseOverlapIntervals(self, intervals: List[List[int]]) -> int:
        iv = sorted(intervals, key=lambda x: x[1])
        ends = [e for _, e in iv]
        best = [0] * (len(iv) + 1)              # best[k] = max kept among the first k intervals
        for k, (s, e) in enumerate(iv, 1):
            j = bisect_right(ends, s, 0, k - 1)  # intervals ending at or before s
            best[k] = max(best[k - 1], best[j] + 1)
        return len(iv) - best[len(iv)]
```

## Interview choice
Approach 1 [Likely], with the exchange argument stated in two sentences. Mention Approach 3 if the interviewer adds weights to the intervals.
