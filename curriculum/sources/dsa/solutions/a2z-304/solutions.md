# Best time to buy and sell stock IV: solutions

[Best Time to Buy and Sell Stock IV (LeetCode 188, Striver A2Z item)](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-iv/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Plain recursion on (day, left, holding).

**Complexity.** Time exponential, space O(n) [Certain].

```python
class Solution:
    def maxProfit(self, k: int, prices: List[int]) -> int:
        def f(i, left, holding):
            if i == len(prices) or (left == 0 and not holding):
                return 0
            skip = f(i + 1, left, holding)
            if holding:
                return max(skip, prices[i] + f(i + 1, left, False))
            return max(skip, -prices[i] + f(i + 1, left - 1, True))
        return f(0, k, False)
```

## Approach 1: 2k-state machine
**Idea.** buy[j] and sell[j] for j = 1..k. State-machine DP is taught on Day 33.

**Why it works.** Each pair of states is the best profit for a fixed stage after a prefix of days; when 2k ≥ n no more than n / 2 transactions are ever useful, so the unlimited answer (sum of rises) applies [Certain].

**Complexity.** Time O(n · k), space O(k) [Certain].

```python
class Solution:
    def maxProfit(self, k: int, prices: List[int]) -> int:
        n = len(prices)
        if 2 * k >= n:
            return sum(max(0, prices[i + 1] - prices[i]) for i in range(n - 1))
        buy = [float("-inf")] * (k + 1)
        sell = [0] * (k + 1)
        for p in prices:
            for j in range(1, k + 1):
                if sell[j - 1] - p > buy[j]:
                    buy[j] = sell[j - 1] - p
                if buy[j] + p > sell[j]:
                    sell[j] = buy[j] + p
        return sell[k]
```

## Interview choice
Approach 1 [Likely].
