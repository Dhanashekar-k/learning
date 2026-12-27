# 295. Find Median from Data Stream: solutions

[LeetCode 295](https://leetcode.com/problems/find-median-from-data-stream/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Keep everything; sort on every query.

**Complexity.** Time O(1) per add, O(n log n) per query; space O(n) [Certain].

```python
class MedianFinder:
    def __init__(self):
        self.nums = []

    def addNum(self, num: int) -> None:
        self.nums.append(num)

    def findMedian(self) -> float:
        a = sorted(self.nums)
        n = len(a)
        return float(a[n // 2]) if n % 2 else (a[n // 2 - 1] + a[n // 2]) / 2
```

## Approach 1: Two heaps
**Idea.** Max-heap for the lower half, min-heap for the upper half, sizes within one. Heaps are taught on Day 18.

**Why it works.** Invariant: every element of `low` is at most every element of `high`, and `low` has the same size as `high` or one more. Pushing into `low` and moving its maximum to `high` keeps the ordering; moving `high`'s minimum back when `high` grows larger restores the sizes. With the invariant, `low`'s top is the lower middle and `high`'s top the upper middle [Certain].

**Complexity.** Time O(log n) per add, O(1) per query; space O(n) [Certain].

```python
import heapq

class MedianFinder:
    def __init__(self):
        self.low, self.high = [], []          # low holds negated values

    def addNum(self, num: int) -> None:
        heapq.heappush(self.low, -num)
        heapq.heappush(self.high, -heapq.heappop(self.low))
        if len(self.high) > len(self.low):
            heapq.heappush(self.low, -heapq.heappop(self.high))

    def findMedian(self) -> float:
        if len(self.low) > len(self.high):
            return float(-self.low[0])
        return (-self.low[0] + self.high[0]) / 2
```

## Approach 2: Sorted list with binary insertion
**Idea.** Keep a sorted list with `bisect.insort`; read the middle directly. Binary search is taught on Day 10.

**Why it works.** The list is sorted after every insertion [Certain].

**Complexity.** Time O(n) per add (element shifting), O(1) per query; space O(n) [Certain]. Competitive at 5·10^4 because the shift is a fast memory move; asymptotically worse.

```python
from bisect import insort

class MedianFinder:
    def __init__(self):
        self.a = []

    def addNum(self, num: int) -> None:
        insort(self.a, num)

    def findMedian(self) -> float:
        a, n = self.a, len(self.a)
        return float(a[n // 2]) if n % 2 else (a[n // 2 - 1] + a[n // 2]) / 2
```

## Interview choice
Approach 1 [Likely]. Follow-ups: if all numbers are in [0, 100], a count array gives O(100) queries; if 99% are, keep counts plus two overflow lists.
