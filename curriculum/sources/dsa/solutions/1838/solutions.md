# 1838. Frequency of the Most Frequent Element: solutions

[LeetCode 1838](https://leetcode.com/problems/frequency-of-the-most-frequent-element/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Sorted; for each target index, take as many nearest smaller elements as the budget allows.

**Complexity.** Time O(n^2), space O(n) for the sorted copy [Certain].

```python
class Solution:
    def maxFrequency(self, nums: List[int], k: int) -> int:
        a = sorted(nums)
        best = 0
        for r in range(len(a)):
            cost, l = 0, r
            while l > 0 and cost + (a[r] - a[l - 1]) <= k:
                l -= 1
                cost += a[r] - a[l]
            best = max(best, r - l + 1)
        return best
```

## Approach 1: Sort plus a sliding window
**Idea.** Keep the largest window whose raise-to-the-right-end cost is within k. Windows are taught on Day 5.

**Why it works.** For a fixed target `a[r]`, the cheapest way to make c elements equal to it uses the c largest elements not above it, i.e. a window ending at r. If `[l, r]` is too expensive, `[l, r + 1]` is too (the target grows and the window grows), so l never needs to move back [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def maxFrequency(self, nums: List[int], k: int) -> int:
        a = sorted(nums)
        l = total = best = 0
        for r, x in enumerate(a):
            total += x
            while x * (r - l + 1) - total > k:
                total -= a[l]
                l += 1
            best = max(best, r - l + 1)
        return best
```

## Approach 2: Prefix sums plus binary search per target
**Idea.** For each r, binary-search the smallest l with `a[r]·(r − l + 1) − (P[r + 1] − P[l]) ≤ k`. Prefix sums are taught on Day 6, binary search on Day 10.

**Why it works.** For fixed r, the cost decreases as l increases, so the feasible l values form a suffix and binary search finds its start [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from itertools import accumulate

class Solution:
    def maxFrequency(self, nums: List[int], k: int) -> int:
        a = sorted(nums)
        P = [0, *accumulate(a)]
        best = 0
        for r, x in enumerate(a):
            lo, hi = 0, r
            while lo < hi:
                mid = (lo + hi) // 2
                if x * (r - mid + 1) - (P[r + 1] - P[mid]) <= k:
                    hi = mid
                else:
                    lo = mid + 1
            best = max(best, r - lo + 1)
        return best
```

## Interview choice
Approach 1 [Likely]; justify why the target should be the window's largest element and why the left end is monotone.
