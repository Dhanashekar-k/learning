# 1870. Minimum Speed to Arrive on Time: solutions

[LeetCode 1870](https://leetcode.com/problems/minimum-speed-to-arrive-on-time/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

All approaches compare times in hundredths with integers, because `hour` has at most two decimals [Likely] and floats such as 2.7 are not exact.

## Brute force
**Idea.** Try every speed in increasing order.

**Complexity.** Time O(V · n) with V up to 10^7, space O(1) [Certain].

```python
class Solution:
    def minSpeedOnTime(self, dist: List[int], hour: float) -> int:
        H = round(hour * 100)
        n = len(dist)
        if H <= 100 * (n - 1):
            return -1
        for v in range(1, 10 ** 7 + 1):
            whole = sum((d + v - 1) // v for d in dist[:-1])
            if 100 * whole * v + 100 * dist[-1] <= H * v:
                return v
        return -1
```

## Approach 1: Binary search on the speed
**Idea.** Feasibility is monotone in speed. Binary search on the answer is taught on Day 11.

**Why it works.** Each ceil(d / v) and d / v is non-increasing in v, so the total time is too; if v works, every larger speed works. The test multiplies the inequality time(v) ≤ hour by 100 · v to stay in integers. At v = 10^7 every ride but the last takes exactly one hour [Likely], so if that fails nothing works; the check H ≤ 100 · (n − 1) catches that case [Certain].

**Complexity.** Time O(n log V), space O(1) [Certain].

```python
class Solution:
    def minSpeedOnTime(self, dist: List[int], hour: float) -> int:
        H = round(hour * 100)
        n = len(dist)
        last = dist[-1]
        head = dist[:-1]

        def ok(v):
            whole = 0
            for d in head:
                whole += (d + v - 1) // v
            return 100 * whole * v + 100 * last <= H * v

        lo, hi = 1, 10 ** 7
        if not ok(hi):
            return -1
        while lo < hi:
            mid = (lo + hi) // 2
            if ok(mid):
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Interview choice
Approach 1 [Likely]; mention the float pitfall explicitly.
