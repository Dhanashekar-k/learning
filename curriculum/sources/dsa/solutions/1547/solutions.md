# 1547. Minimum Cost to Cut a Stick: solutions

[LeetCode 1547](https://leetcode.com/problems/minimum-cost-to-cut-a-stick/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every cut order on the current segment.

**Complexity.** Time O(m! · m), space O(m) recursion [Certain].

```python
class Solution:
    def minCost(self, n: int, cuts: List[int]) -> int:
        def go(lo, hi, inside):
            if not inside:
                return 0
            return (hi - lo) + min(go(lo, c, [x for x in inside if x < c]) + go(c, hi, [x for x in inside if x > c])
                                   for c in inside)
        return go(0, n, sorted(cuts))
```

## Approach 1: Interval DP over sorted cut positions
**Idea.** dp between pairs of cut positions (including the stick ends). Interval DP is taught on Day 43.

**Why it works.** The first cut made inside (p[i], p[j]) costs p[j] − p[i] whichever it is, and splits the segment into two independent segments; minimising over the first cut covers every order [Certain].

**Complexity.** Time O(m^3), space O(m^2) with m = cuts + 2 [Certain].

```python
class Solution:
    def minCost(self, n: int, cuts: List[int]) -> int:
        p = [0] + sorted(cuts) + [n]
        m = len(p)
        dp = [[0] * m for _ in range(m)]
        for gap in range(2, m):
            for i in range(m - gap):
                j = i + gap
                dp[i][j] = p[j] - p[i] + min(dp[i][k] + dp[k][j] for k in range(i + 1, j))
        return dp[0][m - 1]
```

## Approach 2: Memoised recursion on cut indices
**Idea.** The same recurrence top-down.

**Why it works.** cost(i, j) depends only on the indices [Certain].

**Complexity.** Time O(m^3), space O(m^2) [Certain].

```python
from functools import cache

class Solution:
    def minCost(self, n: int, cuts: List[int]) -> int:
        p = [0] + sorted(cuts) + [n]

        @cache
        def cost(i, j):
            if j - i < 2:
                return 0
            return p[j] - p[i] + min(cost(i, k) + cost(k, j) for k in range(i + 1, j))

        return cost(0, len(p) - 1)
```

## Interview choice
Approach 1 [Likely]; say "index by cuts, not by length" up front.
