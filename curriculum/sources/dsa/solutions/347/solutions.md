# 347. Top K Frequent Elements: solutions

[LeetCode 347](https://leetcode.com/problems/top-k-frequent-elements/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Count each distinct value with a full scan, sort the values by count, take k.

**Complexity.** Time O(n·d + d log d), O(n^2) when most values are distinct; space O(d) [Certain].

```python
class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        values = list(set(nums))
        counts = {v: nums.count(v) for v in values}
        values.sort(key=lambda v: -counts[v])
        return values[:k]
```

## Approach 1: Counter, then sort by count
**Idea.** Count in one pass, sort the distinct values by count. The simple correct answer; counting is taught on Day 3, sorting by a key on Days 1 and 2.

**Why it works.** After counting, the k most frequent values are the first k in descending count order; the answer is unique, so ties at the boundary do not occur [Certain].

**Complexity.** Time O(n + d log d), space O(d) [Certain].

```python
from collections import Counter

class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        cnt = Counter(nums)
        return sorted(cnt, key=cnt.__getitem__, reverse=True)[:k]
```

## Approach 2: Buckets by frequency
**Idea.** Put each value in a bucket indexed by its count, then read buckets from the highest count down. Uses only Day 3 tools.

**Why it works.** Invariant: `bucket[f]` contains exactly the values with frequency f. Reading f from n down to 1 lists values in non-increasing frequency, so the first k read are the k most frequent [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        cnt = Counter(nums)
        bucket = [[] for _ in range(len(nums) + 1)]
        for v, f in cnt.items():
            bucket[f].append(v)
        res = []
        for f in range(len(nums), 0, -1):
            for v in bucket[f]:
                res.append(v)
                if len(res) == k:
                    return res
        return res
```

## Approach 3: Min-heap of size k
**Idea.** Keep the k most frequent values seen so far in a min-heap keyed by count; a value with a larger count than the heap's minimum replaces it. Heaps are taught on Day 18.

**Why it works.** Invariant: after processing some distinct values, the heap holds the k most frequent among them, with the smallest of those at the root; any later value that belongs in the top k has a count above the root's [Certain].

**Complexity.** Time O(n + d log k), space O(d + k) [Certain]. The right choice when values arrive as a stream or k is much smaller than d.

```python
import heapq
from collections import Counter

class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        cnt = Counter(nums)
        heap = []
        for v, f in cnt.items():
            if len(heap) < k:
                heapq.heappush(heap, (f, v))
            elif f > heap[0][0]:
                heapq.heapreplace(heap, (f, v))
        return [v for _, v in heap]
```

## Approach 4: Quickselect on the distinct values
**Idea.** Partition the distinct values around a random pivot count into three parts (more frequent, equally frequent, less frequent) until position k − 1 falls inside the "equal" part; the first k positions are then the answer. Quickselect is in the sorting coverage lesson on Day 15; the three-way split is Sort Colors' partition from Day 4.

**Why it works.** After a partition, every value before the equal block has a larger count than the pivot and every value after it a smaller one, so recursing only into the side containing position k − 1 fixes the boundary without sorting either side. The three-way split matters: with a two-way partition, many values sharing one count (common here: most values occur once) make every round peel off a single element, which is quadratic [Certain].

**Complexity.** Expected time O(n) (O(d) for the selection after counting), worst case O(d^2) with unlucky pivots; space O(d) [Certain].

```python
import random
from collections import Counter

class Solution:
    def topKFrequent(self, nums: List[int], k: int) -> List[int]:
        cnt = Counter(nums)
        vals = list(cnt)
        lo, hi = 0, len(vals) - 1
        while True:
            pivot = cnt[vals[random.randint(lo, hi)]]
            lt, i, gt = lo, lo, hi          # vals[lo:lt] > pivot, vals[lt:i] == pivot, vals[gt+1:hi+1] < pivot
            while i <= gt:
                c = cnt[vals[i]]
                if c > pivot:
                    vals[lt], vals[i] = vals[i], vals[lt]
                    lt += 1
                    i += 1
                elif c < pivot:
                    vals[gt], vals[i] = vals[i], vals[gt]
                    gt -= 1
                else:
                    i += 1
            if k - 1 < lt:
                hi = lt - 1
            elif k - 1 > gt:
                lo = gt + 1
            else:
                return vals[:k]
```

## Interview choice
Approach 2 for the linear bound, or Approach 3 if you want to show heap fluency and the interviewer mentions streaming [Likely]. Say the trade-off: buckets are O(n) but need memory proportional to n; the heap is O(n log k) with only k entries beyond the counts. Quickselect is the answer to "can you avoid both?", with its O(d^2) worst case stated.
