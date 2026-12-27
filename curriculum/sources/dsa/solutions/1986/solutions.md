# 1986. Minimum Number of Work Sessions to Finish the Tasks: solutions

[LeetCode 1986](https://leetcode.com/problems/minimum-number-of-work-sessions-to-finish-the-tasks/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Backtracking bin packing.

**Complexity.** Time exponential, space O(n) [Certain].

```python
class Solution:
    def minSessions(self, tasks: List[int], sessionTime: int) -> int:
        order = sorted(tasks, reverse=True)
        best, bins = [len(tasks)], []

        def go(i):
            if len(bins) >= best[0]:
                return
            if i == len(order):
                best[0] = len(bins)
                return
            t = order[i]
            for b in range(len(bins)):
                if bins[b] + t <= sessionTime:
                    bins[b] += t
                    go(i + 1)
                    bins[b] -= t
            bins.append(t)
            go(i + 1)
            bins.pop()

        go(0)
        return best[0]
```

## Approach 1: Bitmask DP over (sessions, open load)
**Idea.** Smallest pair per subset. Taught on Day 43.

**Why it works.** A smaller session count dominates (opening one more session reaches any state of the larger count), and with equal counts a smaller open load dominates; so keeping the lexicographic minimum per mask loses nothing [Certain].

**Complexity.** Time O(2^n · n), space O(2^n) [Certain].

```python
class Solution:
    def minSessions(self, tasks: List[int], sessionTime: int) -> int:
        n = len(tasks)
        best = [(n + 1, 0)] * (1 << n)
        best[0] = (1, 0)
        for mask in range(1 << n):
            k, load = best[mask]
            if k > n:
                continue
            for i in range(n):
                if not mask >> i & 1:
                    t = tasks[i]
                    cand = (k, load + t) if load + t <= sessionTime else (k + 1, t)
                    nm = mask | 1 << i
                    if cand < best[nm]:
                        best[nm] = cand
        return best[-1][0]
```

## Approach 2: Submask DP over feasible sessions
**Idea.** Peel off one full session at a time. Taught on Day 43.

**Why it works.** Any packing is a sequence of disjoint feasible subsets; forcing each peeled subset to contain the lowest remaining task counts each packing once and keeps every option [Certain].

**Complexity.** Time O(3^n), space O(2^n) [Certain].

```python
class Solution:
    def minSessions(self, tasks: List[int], sessionTime: int) -> int:
        n = len(tasks)
        total = [0] * (1 << n)
        for m in range(1, 1 << n):
            low = m & -m
            total[m] = total[m ^ low] + tasks[low.bit_length() - 1]
        dp = [n] * (1 << n)
        dp[0] = 0
        for m in range(1, 1 << n):
            low = m & -m
            rest = m ^ low
            s = rest
            while True:
                part = s | low
                if total[part] <= sessionTime and dp[m ^ part] + 1 < dp[m]:
                    dp[m] = dp[m ^ part] + 1
                if s == 0:
                    break
                s = (s - 1) & rest
        return dp[-1]
```

## Interview choice
Approach 1 [Likely].
