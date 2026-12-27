# 703. Kth Largest Element in a Stream: solutions

[LeetCode 703](https://leetcode.com/problems/kth-largest-element-in-a-stream/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Keep everything, sort on each `add`.

**Complexity.** Time O(n log n) per `add`, space O(n) [Certain].

```python
class KthLargest:
    def __init__(self, k: int, nums: List[int]):
        self.k = k
        self.vals = list(nums)

    def add(self, val: int) -> int:
        self.vals.append(val)
        self.vals.sort()
        return self.vals[-self.k]
```

## Approach 1: Min-heap of the k largest
**Idea.** Keep the k largest values in a min-heap; its top is the answer. Taught on Day 18.

**Why it works.** Invariant: the heap holds the k largest values seen (all of them while fewer than k have arrived). A new value either belongs to the top k (it is pushed and the old k-th is popped) or not (it is pushed and immediately popped); the k-th largest of the top k is their minimum [Certain].

**Complexity.** Time O(n log n) to build in the worst case (O(n + (n − k) log n) with heapify), O(log k) per `add`; space O(k) [Certain].

```python
import heapq

class KthLargest:
    def __init__(self, k: int, nums: List[int]):
        self.k = k
        self.heap = list(nums)
        heapq.heapify(self.heap)
        while len(self.heap) > k:
            heapq.heappop(self.heap)

    def add(self, val: int) -> int:
        if len(self.heap) < self.k:
            heapq.heappush(self.heap, val)
        elif val > self.heap[0]:
            heapq.heapreplace(self.heap, val)
        return self.heap[0]
```

## Approach 2: Sorted list with binary insertion
**Idea.** Keep all values sorted; insert with `bisect.insort` and read index `−k`. Binary search is taught on Day 10.

**Why it works.** The list stays sorted, so position `−k` is the k-th largest [Certain].

**Complexity.** Time O(log n) to find the spot plus O(n) to shift elements per `add`; space O(n) [Certain]. The shift is a fast memory move, so at these sizes it is competitive; it is not the asymptotic answer.

```python
from bisect import insort

class KthLargest:
    def __init__(self, k: int, nums: List[int]):
        self.k = k
        self.vals = sorted(nums)

    def add(self, val: int) -> int:
        insort(self.vals, val)
        return self.vals[-self.k]
```

## Interview choice
Approach 1 [Likely]. Say why a min-heap of size k, not a max-heap of everything.
