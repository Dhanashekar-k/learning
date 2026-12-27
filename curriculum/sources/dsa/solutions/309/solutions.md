# 309. Best Time to Buy and Sell Stock with Cooldown: solutions

[LeetCode 309](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-cooldown/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every buy/sell/wait choice; a sell skips the next day.

**Complexity.** Time O(2^n), space O(n) recursion [Certain].

```python
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        def go(i, holding):
            if i >= len(prices):
                return 0
            wait = go(i + 1, holding)
            if holding:
                return max(wait, prices[i] + go(i + 2, False))
            return max(wait, -prices[i] + go(i + 1, True))
        return go(0, False)
```

## Approach 1: Three-state machine
**Idea.** Track the best profit in each of the states hold, sold today, rest. Taught on Day 33.

**Why it works.** Every valid plan ends each day in exactly one state, and the transitions (rest → hold by buying, hold → sold by selling, sold → rest forced, staying in hold or rest) are the only legal moves, so the maxima over plans follow the recurrences [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        hold, sold, rest = float("-inf"), 0, 0
        for p in prices:
            hold, sold, rest = max(hold, rest - p), hold + p, max(rest, sold)
        return max(sold, rest)
```

## Approach 2: Memoised recursion on (day, holding)
**Idea.** The brute force with a cache; a sell jumps two days ahead.

**Why it works.** The future depends only on (day, holding) [Certain]. Depth reaches n = 5000, so the limit is raised.

**Complexity.** Time O(n), space O(n) [Certain].

```python
import sys

class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        sys.setrecursionlimit(20000)
        memo = {}

        def go(i, holding):
            if i >= len(prices):
                return 0
            key = (i, holding)
            if key not in memo:
                wait = go(i + 1, holding)
                if holding:
                    memo[key] = max(wait, prices[i] + go(i + 2, False))
                else:
                    memo[key] = max(wait, -prices[i] + go(i + 1, True))
            return memo[key]

        return go(0, False)
```

## Interview choice
Approach 1 [Likely]; draw the three-state diagram first, then read the recurrences off it.
