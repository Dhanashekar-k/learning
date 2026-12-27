# 2336. Smallest Number in Infinite Set: solutions

[LeetCode 2336](https://leetcode.com/problems/smallest-number-in-infinite-set/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Boolean array scanned from 1.

**Complexity.** Time O(n) per pop, space O(n) [Certain].

```python
class SmallestInfiniteSet:
    def __init__(self):
        self.removed = set()

    def popSmallest(self) -> int:
        x = 1
        while x in self.removed:
            x += 1
        self.removed.add(x)
        return x

    def addBack(self, num: int) -> None:
        self.removed.discard(num)
```

## Approach 1: Counter plus heap of re-added numbers
**Idea.** Untouched numbers are implicit. Heaps are taught on Day 18.

**Why it works.** Everything at or above next has never been popped, so it is present; everything below next is present only if re-added, and those live in the heap. The minimum is the smaller of the heap top and next, and the heap top is always below next [Certain].

**Complexity.** Time O(log n) per call, space O(n) [Certain].

```python
import heapq

class SmallestInfiniteSet:
    def __init__(self):
        self.next = 1
        self.heap = []
        self.inheap = set()

    def popSmallest(self) -> int:
        if self.heap:
            x = heapq.heappop(self.heap)
            self.inheap.discard(x)
            return x
        self.next += 1
        return self.next - 1

    def addBack(self, num: int) -> None:
        if num < self.next and num not in self.inheap:
            self.inheap.add(num)
            heapq.heappush(self.heap, num)
```

## Interview choice
Approach 1 [Likely].
