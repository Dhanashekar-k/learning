# K-th Largest element in an array: solutions

[K-th Largest element in an array (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/k-th-largest-element-in-an-array?category=theory-and-implementation&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Sort and index.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def kthLargestElement(self, nums: List[int], k: int) -> int:
        return sorted(nums)[len(nums) - k]
```

## Approach 1: Size-k min-heap
**Idea.** Keep the k largest. Heaps are taught on Day 18.

**Why it works.** A value smaller than the k-th largest so far can never become the k-th largest later, so popping the heap minimum when the size exceeds k loses nothing [Certain].

**Complexity.** Time O(n log k), space O(k) [Certain].

```python
import heapq

class Solution:
    def kthLargestElement(self, nums: List[int], k: int) -> int:
        heap = []
        for x in nums:
            heapq.heappush(heap, x)
            if len(heap) > k:
                heapq.heappop(heap)
        return heap[0]
```

## Approach 2: Quickselect with a random pivot
**Idea.** Partition and recurse into one side. Taught on Day 15.

**Why it works.** After a three-way partition the pivot block sits at its final sorted positions; the answer's index n − k is in exactly one block [Certain].

**Complexity.** Time O(n) expected, space O(1) besides the copies [Certain].

```python
import random

class Solution:
    def kthLargestElement(self, nums: List[int], k: int) -> int:
        a = nums[:]
        target = len(a) - k
        lo, hi = 0, len(a) - 1
        while True:
            p = a[random.randint(lo, hi)]
            lt, i, gt = lo, lo, hi
            while i <= gt:
                if a[i] < p:
                    a[lt], a[i] = a[i], a[lt]
                    lt += 1
                    i += 1
                elif a[i] > p:
                    a[i], a[gt] = a[gt], a[i]
                    gt -= 1
                else:
                    i += 1
            if target < lt:
                hi = lt - 1
            elif target > gt:
                lo = gt + 1
            else:
                return p
```

## Interview choice
Approach 1 in interviews, Approach 2 when asked for linear expected time [Likely].
