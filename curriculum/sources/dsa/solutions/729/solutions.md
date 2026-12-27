# 729. My Calendar I: solutions

[LeetCode 729](https://leetcode.com/problems/my-calendar-i/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Compare with every stored event.

**Complexity.** Time O(n) per call, space O(n) [Certain].

```python
class MyCalendar:
    def __init__(self):
        self.events = []

    def book(self, startTime: int, endTime: int) -> bool:
        for a, b in self.events:
            if startTime < b and a < endTime:
                return False
        self.events.append((startTime, endTime))
        return True
```

## Approach 1: Sorted starts with binary search
**Idea.** Only the neighbours in start order can overlap. Binary search is taught on Day 10.

**Why it works.** Stored events are pairwise disjoint, so sorted by start they are also sorted by end. Any event starting before s other than the immediate predecessor ends before the predecessor starts, so it cannot reach s if the predecessor does not; symmetrically for events after. Half-open intervals touch without overlapping [Certain].

**Complexity.** Time O(log n) search + O(n) insertion per call, space O(n) [Certain].

```python
from bisect import bisect_right

class MyCalendar:
    def __init__(self):
        self.starts = []
        self.ends = []

    def book(self, startTime: int, endTime: int) -> bool:
        i = bisect_right(self.starts, startTime)
        if i > 0 and self.ends[i - 1] > startTime:
            return False
        if i < len(self.starts) and self.starts[i] < endTime:
            return False
        self.starts.insert(i, startTime)
        self.ends.insert(i, endTime)
        return True
```

## Interview choice
Approach 1 [Likely]; LeetCode's Python signature names the arguments `startTime` and `endTime` in current versions [Likely], older versions used `start` and `end`.
