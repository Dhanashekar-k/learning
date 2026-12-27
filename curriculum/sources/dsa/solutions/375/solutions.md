# 375. Guess Number Higher or Lower II: solutions

[LeetCode 375](https://leetcode.com/problems/guess-number-higher-or-lower-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Plain minimax recursion.

**Complexity.** Time exponential, space O(n) [Certain].

```python
class Solution:
    def getMoneyAmount(self, n: int) -> int:
        def f(lo, hi):
            if lo >= hi:
                return 0
            return min(x + max(f(lo, x - 1), f(x + 1, hi)) for x in range(lo, hi + 1))
        return f(1, n)
```

## Approach 1: Interval DP by length
**Idea.** Bottom-up minimax table. Taught on Day 43.

**Why it works.** After guessing x the opponent sends you to the costlier side, so the cost of x is x plus the worse subinterval; you choose the best x [Certain].

**Complexity.** Time O(n³), space O(n²) [Certain].

```python
class Solution:
    def getMoneyAmount(self, n: int) -> int:
        dp = [[0] * (n + 2) for _ in range(n + 2)]
        for length in range(2, n + 1):
            for lo in range(1, n - length + 2):
                hi = lo + length - 1
                dp[lo][hi] = min(x + max(dp[lo][x - 1], dp[x + 1][hi]) for x in range(lo, hi + 1))
        return dp[1][n]
```

## Interview choice
Approach 1 [Likely].
