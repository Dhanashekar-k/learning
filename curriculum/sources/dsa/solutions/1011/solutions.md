# 1011. Capacity To Ship Packages Within D Days: solutions

[LeetCode 1011](https://leetcode.com/problems/capacity-to-ship-packages-within-d-days/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try capacities from the heaviest package upwards; simulate greedy loading for each.

**Complexity.** Time O((sum − max)·n), space O(1) [Certain].

```python
class Solution:
    def shipWithinDays(self, weights: List[int], days: int) -> int:
        def need(c):
            d, load = 1, 0
            for w in weights:
                if load + w > c:
                    d, load = d + 1, 0
                load += w
            return d

        c = max(weights)
        while need(c) > days:
            c += 1
        return c
```

## Approach 1: Binary search on the capacity
**Idea.** Find the first capacity in `[max, sum]` that ships within `days`, testing each with the greedy count. Taught on Day 11.

**Why it works.** For a fixed capacity, greedy loading (fill each day as far as possible) minimises the number of days: any schedule can be shifted to put more on earlier days without increasing the count. The greedy count is non-increasing in the capacity, so feasibility is monotone and the boundary search applies; `max` is the smallest capacity that can carry every package and `sum` always fits [Certain].

**Complexity.** Time O(n log(sum − max)), space O(1) [Certain].

```python
class Solution:
    def shipWithinDays(self, weights: List[int], days: int) -> int:
        def need(c):
            d, load = 1, 0
            for w in weights:
                if load + w > c:
                    d, load = d + 1, 0
                load += w
            return d

        lo, hi = max(weights), sum(weights)
        while lo < hi:
            mid = (lo + hi) // 2
            if need(mid) <= days:
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Interview choice
Approach 1 [Likely]. The two sentences to say: "greedy loading is optimal for a fixed capacity" and "feasibility is monotone in capacity", then the bounds `[max, sum]`.
