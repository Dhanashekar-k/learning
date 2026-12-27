# 1482. Minimum Number of Days to Make m Bouquets: solutions

[LeetCode 1482](https://leetcode.com/problems/minimum-number-of-days-to-make-m-bouquets/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every distinct bloom day in increasing order.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def minDays(self, bloomDay: List[int], m: int, k: int) -> int:
        def can(d):
            made = run = 0
            for b in bloomDay:
                run = run + 1 if b <= d else 0
                if run == k:
                    made, run = made + 1, 0
            return made >= m

        for d in sorted(set(bloomDay)):
            if can(d):
                return d
        return -1
```

## Approach 1: Binary search on the day
**Idea.** Find the first day on which the greedy scan makes m bouquets. Taught on Day 11.

**Why it works.** For a fixed day, cutting a bouquet as soon as k consecutive bloomed flowers appear makes the maximum number of bouquets (an exchange argument: an earlier cut never blocks a later one). More days only bloom more flowers, so the predicate is monotone; when `m·k ≤ n`, day `max(bloomDay)` always works [Certain].

**Complexity.** Time O(n log(max − min)), space O(1) [Certain].

```python
class Solution:
    def minDays(self, bloomDay: List[int], m: int, k: int) -> int:
        if m * k > len(bloomDay):
            return -1

        def can(d):
            made = run = 0
            for b in bloomDay:
                run = run + 1 if b <= d else 0
                if run == k:
                    made, run = made + 1, 0
                    if made >= m:
                        return True
            return False

        lo, hi = min(bloomDay), max(bloomDay)
        while lo < hi:
            mid = (lo + hi) // 2
            if can(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Approach 2: Binary search over the sorted distinct days
**Idea.** The answer is always one of the bloom days, so binary-search an index into the sorted distinct days instead of the numeric range.

**Why it works.** The predicate only changes value at a bloom day, so the first true day in the range is a bloom day; searching the sorted list of them gives the same boundary [Certain].

**Complexity.** Time O(n log n) (sorting dominates; at most about 17 checks), space O(n) [Certain].

```python
class Solution:
    def minDays(self, bloomDay: List[int], m: int, k: int) -> int:
        if m * k > len(bloomDay):
            return -1

        def can(d):
            made = run = 0
            for b in bloomDay:
                run = run + 1 if b <= d else 0
                if run == k:
                    made, run = made + 1, 0
            return made >= m

        days = sorted(set(bloomDay))
        lo, hi = 0, len(days) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if can(days[mid]):
                hi = mid
            else:
                lo = mid + 1
        return days[lo]
```

## Interview choice
Approach 1 [Likely]. State the −1 guard, the greedy check and its optimality, and monotonicity, then the search.
