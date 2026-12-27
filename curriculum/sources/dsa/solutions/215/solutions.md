# 215. Kth Largest Element in an Array: solutions

[LeetCode 215](https://leetcode.com/problems/kth-largest-element-in-an-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Sort and index from the end.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        return sorted(nums)[len(nums) - k]
```

## Approach 1: Min-heap of size k
**Idea.** Keep the k largest seen so far; the top is the answer. Taught on Day 18.

**Why it works.** Invariant: after processing a prefix, the heap holds that prefix's k largest elements (all of them if fewer than k). The k-th largest overall is the smallest of the k largest [Certain].

**Complexity.** Time O(n log k), space O(k) [Certain].

```python
import heapq

class Solution:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        heap = nums[:k]
        heapq.heapify(heap)
        for x in nums[k:]:
            if x > heap[0]:
                heapq.heapreplace(heap, x)
        return heap[0]
```

## Approach 2: Quickselect with a random pivot and three-way partition
**Idea.** Partition around a random pivot into greater, equal and smaller parts; recurse only into the part containing the k-th largest. Quickselect is taught in the sorting coverage lesson on Day 15.

**Why it works.** If the greater part has at least k elements, the answer is in it; otherwise if greater plus equal reaches k, the pivot is the answer; otherwise it is the (k − greater − equal)-th largest of the smaller part. The three-way split keeps duplicates from causing quadratic behaviour, and a random pivot gives expected linear time [Certain].

**Complexity.** Time O(n) expected, O(n^2) worst case with vanishing probability; space O(n) for the lists built here [Certain].

```python
import random

class Solution:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        a = nums
        while True:
            pivot = random.choice(a)
            greater = [x for x in a if x > pivot]
            equal = sum(1 for x in a if x == pivot)
            if k <= len(greater):
                a = greater
            elif k <= len(greater) + equal:
                return pivot
            else:
                k -= len(greater) + equal
                a = [x for x in a if x < pivot]
```

## Approach 3: Counting over the value range
**Idea.** Values lie in ±10^4: count each value, then walk from the largest value down until k elements have been passed.

**Why it works.** Walking the counts from high to low lists the elements in descending order [Certain].

**Complexity.** Time O(n + R) with R = 2·10^4 + 1, space O(R) [Certain]. Only valid because the range is small.

```python
class Solution:
    def findKthLargest(self, nums: List[int], k: int) -> int:
        lo, hi = min(nums), max(nums)
        cnt = [0] * (hi - lo + 1)
        for x in nums:
            cnt[x - lo] += 1
        for v in range(hi - lo, -1, -1):
            k -= cnt[v]
            if k <= 0:
                return v + lo
        return lo
```

## Interview choice
Approach 1 [Likely] as the reliable answer; then offer Approach 2 for expected O(n) and explain why the pivot must be random and the partition three-way.
