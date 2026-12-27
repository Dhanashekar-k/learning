# 279. Perfect Squares: solutions

[LeetCode 279](https://leetcode.com/problems/perfect-squares/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Plain recursion over the last square.

**Complexity.** Time exponential, space O(n) [Certain].

```python
class Solution:
    def numSquares(self, n: int) -> int:
        def f(m):
            if m == 0:
                return 0
            best, k = m, 1
            while k * k <= m:
                best = min(best, 1 + f(m - k * k))
                k += 1
            return best
        return f(n)
```

## Approach 1: Bottom-up DP over amounts
**Idea.** Coin change with square coins. Taught on Day 29.

**Why it works.** Any optimal sum has a last square s, and the rest is an optimal sum for m − s, so dp[m] = 1 + min dp[m − s] [Certain].

**Complexity.** Time O(n √n), space O(n) [Certain].

```python
class Solution:
    def numSquares(self, n: int) -> int:
        squares = [k * k for k in range(1, int(n ** 0.5) + 2) if k * k <= n]
        dp = [0] + [n] * n
        for m in range(1, n + 1):
            best = m
            for s in squares:
                if s > m:
                    break
                v = dp[m - s] + 1
                if v < best:
                    best = v
            dp[m] = best
        return dp[n]
```

## Approach 2: Four-square and three-square theorems
**Idea.** The answer is at most 4; it is 4 exactly when n = 4^a (8b + 7). Number theory is Day 36; Legendre's theorem itself is not in the plan.

**Why it works.** Lagrange: every n is a sum of four squares; Legendre: n is a sum of three squares unless n = 4^a (8b + 7). Testing 1 and 2 directly settles the rest [Certain].

**Complexity.** Time O(√n), space O(1) [Certain].

```python
from math import isqrt

class Solution:
    def numSquares(self, n: int) -> int:
        def square(x):
            r = isqrt(x)
            return r * r == x

        if square(n):
            return 1
        m = n
        while m % 4 == 0:
            m //= 4
        if m % 8 == 7:
            return 4
        for a in range(1, isqrt(n) + 1):
            if square(n - a * a):
                return 2
        return 3
```

## Interview choice
Approach 1 [Likely]; mention Approach 2 as a follow-up.
