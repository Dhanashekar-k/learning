# 2542. Maximum Subsequence Score: solutions

[LeetCode 2542](https://leetcode.com/problems/maximum-subsequence-score/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every k-subset of indices.

**Complexity.** Time O(C(n, k) · k), space O(k) [Certain].

```python
from itertools import combinations

class Solution:
    def maxScore(self, nums1: List[int], nums2: List[int], k: int) -> int:
        return max(sum(nums1[i] for i in s) * min(nums2[i] for i in s)
                   for s in combinations(range(len(nums1)), k))
```

## Approach 1: Sort by nums2 descending, keep the top-k nums1 in a heap
**Idea.** Fix the minimum nums2 by scanning in descending order. Sorting is taught on Day 13, heaps on Day 18.

**Why it works.** Consider the optimal set S and its member m with the smallest nums2 (latest in the scan order). When the scan reaches m, every member of S has been seen, and the heap holds the k largest nums1 among seen indices, whose sum is at least S's sum; every heap member has nums2 ≥ nums2[m], so the candidate sum × nums2[m] ≥ score(S). Every candidate is the score lower bound of a real k-set, so no candidate exceeds the optimum [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
import heapq

class Solution:
    def maxScore(self, nums1: List[int], nums2: List[int], k: int) -> int:
        heap, total, best = [], 0, 0
        for b, a in sorted(zip(nums2, nums1), reverse=True):
            heapq.heappush(heap, a)
            total += a
            if len(heap) > k:
                total -= heapq.heappop(heap)
            if len(heap) == k:
                best = max(best, total * b)
        return best
```

## Interview choice
Approach 1 [Likely]; state the "fix the minimum" argument first.
