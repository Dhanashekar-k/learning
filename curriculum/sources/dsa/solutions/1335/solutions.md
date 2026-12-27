# 1335. Minimum Difficulty of a Job Schedule: solutions

[LeetCode 1335](https://leetcode.com/problems/minimum-difficulty-of-a-job-schedule/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every set of d − 1 cut positions.

**Complexity.** Time O(C(n − 1, d − 1) · n), space O(d) [Certain].

```python
from itertools import combinations

class Solution:
    def minDifficulty(self, jobDifficulty: List[int], d: int) -> int:
        n = len(jobDifficulty)
        if n < d:
            return -1
        best = float("inf")
        for cuts in combinations(range(1, n), d - 1):
            bounds = (0,) + cuts + (n,)
            best = min(best, sum(max(jobDifficulty[a:b]) for a, b in zip(bounds, bounds[1:])))
        return best
```

## Approach 1: DP over days and prefixes
**Idea.** Choose where the last day starts. Partition DP is taught on Days 29 and 31.

**Why it works.** In any schedule of the first i jobs over k days, the last day covers jobs j..i−1 for some j ≥ k − 1 (so earlier days each get a job), and the first j jobs form a k − 1 day schedule, optimal in an optimal solution. Scanning j downward maintains the last day's maximum in O(1) per step [Certain].

**Complexity.** Time O(d · n^2), space O(n) [Certain].

```python
class Solution:
    def minDifficulty(self, jobDifficulty: List[int], d: int) -> int:
        a, n = jobDifficulty, len(jobDifficulty)
        if n < d:
            return -1
        INF = float("inf")
        prev = [0] + [INF] * n
        for k in range(1, d + 1):
            cur = [INF] * (n + 1)
            for i in range(k, n + 1):
                hi, best = 0, INF
                for j in range(i - 1, k - 2, -1):
                    if a[j] > hi:
                        hi = a[j]
                    v = prev[j] + hi
                    if v < best:
                        best = v
                cur[i] = best
            prev = cur
        return prev[n]
```

## Approach 2: Monotonic stack per day, O(d · n)
**Idea.** For a fixed k, process jobs left to right keeping a stack of (job value, best cost of a last-day block whose maximum is that value). Monotonic stacks are taught on Day 9.

**Why it works.** cur[i] is the minimum over starts j of prev[j] + max(a[j..i−1]). The stack groups the starts by that maximum: one entry per group, maxima strictly decreasing from bottom to top, each holding the smallest prev[j] in its group and the best value over all starts up to and including the group. When job i − 1 (value x) arrives, every group whose maximum is ≤ x now has maximum x, so those entries merge, together with the new start j = i − 1, into one entry with the smallest prev. Every job after the remaining top entry's job is smaller than it, so starts in older groups keep their maximum and their best is the top entry's stored value. Hence cur[i] = min(merged prev + x, top's stored value) [Certain]. Each job is pushed and popped at most once per day.

**Complexity.** Time O(d · n), space O(n) [Certain].

```python
class Solution:
    def minDifficulty(self, jobDifficulty: List[int], d: int) -> int:
        a, n = jobDifficulty, len(jobDifficulty)
        if n < d:
            return -1
        INF = float("inf")
        prev = [0] + [INF] * n            # prev[j]: best for the first j jobs with k - 1 days
        for k in range(1, d + 1):
            cur = [INF] * (n + 1)
            stack = []                    # entries: (max value of block, min prev before block, cur value at this entry)
            for i in range(1, n + 1):
                x = a[i - 1]
                before = prev[i - 1]      # a new block that starts at job i - 1
                while stack and stack[-1][0] <= x:
                    before = min(before, stack.pop()[1])
                best = before + x
                if stack:
                    best = min(best, stack[-1][2])
                stack.append((x, before, best))
                if i >= k:
                    cur[i] = best
            prev = cur
        return prev[n]
```

## Interview choice
Approach 1 [Likely]; n ≤ 300 makes it more than fast enough.
