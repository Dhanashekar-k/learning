# Book Allocation Problem: solutions

[Book Allocation Problem (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/book-allocation-problem?category=faqs&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Every placement of m − 1 cuts.

**Complexity.** Time O(C(n − 1, m − 1) · n), space O(m) [Certain].

```python
from itertools import combinations

class Solution:
    def findPages(self, nums: List[int], m: int) -> int:
        n = len(nums)
        if m > n:
            return -1
        best = float("inf")
        for cuts in combinations(range(1, n), m - 1):
            b = (0,) + cuts + (n,)
            best = min(best, max(sum(nums[x:y]) for x, y in zip(b, b[1:])))
        return best
```

## Approach 1: Binary search on the page cap
**Idea.** Greedy student count per cap. Taught on Day 11.

**Why it works.** Greedy packing gives the fewest blocks for a cap P; if that is ≤ m ≤ n, blocks can be split until there are exactly m non-empty ones without exceeding P. Feasibility is monotone in P [Certain].

**Complexity.** Time O(n log Σ), space O(1) [Certain].

```python
class Solution:
    def findPages(self, nums: List[int], m: int) -> int:
        if m > len(nums):
            return -1

        def students(cap):
            count, cur = 1, 0
            for x in nums:
                if cur + x > cap:
                    count += 1
                    cur = 0
                cur += x
            return count

        lo, hi = max(nums), sum(nums)
        while lo < hi:
            mid = (lo + hi) // 2
            if students(mid) <= m:
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Interview choice
Approach 1 [Likely]; it is the same pattern as LeetCode 410.
