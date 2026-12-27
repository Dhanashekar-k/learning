# 1235. Maximum Profit in Job Scheduling: solutions

[LeetCode 1235](https://leetcode.com/problems/maximum-profit-in-job-scheduling/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** All subsets.

**Complexity.** Time O(2^n · n²), space O(n) [Certain].

```python
class Solution:
    def jobScheduling(self, startTime: List[int], endTime: List[int], profit: List[int]) -> int:
        n, best = len(profit), 0
        for mask in range(1 << n):
            idx = [i for i in range(n) if mask >> i & 1]
            if all(endTime[a] <= startTime[b] or endTime[b] <= startTime[a] for x, a in enumerate(idx) for b in idx[x + 1:]):
                best = max(best, sum(profit[i] for i in idx))
        return best
```

## Approach 1: Sort by end, DP with binary search
**Idea.** Weighted interval scheduling. DP is taught on Day 33; binary search on Day 10.

**Why it works.** In an optimal set restricted to the first k jobs, the k-th job is either unused or used together with an optimal set of jobs ending by its start, which form a prefix in end order [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from bisect import bisect_right

class Solution:
    def jobScheduling(self, startTime: List[int], endTime: List[int], profit: List[int]) -> int:
        jobs = sorted(zip(endTime, startTime, profit))
        ends = [e for e, _, _ in jobs]
        best = [0] * (len(jobs) + 1)
        for k, (e, s, p) in enumerate(jobs):
            best[k + 1] = max(best[k], p + best[bisect_right(ends, s, 0, k)])
        return best[-1]
```

## Interview choice
Approach 1 [Likely].
