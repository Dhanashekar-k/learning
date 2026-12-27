# 122. Best Time to Buy and Sell Stock II: solutions

[LeetCode 122](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every buy/sell/wait choice, respecting "hold at most one share".

**Complexity.** Time O(2^n), space O(n) recursion [Certain].

```python
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        def go(i, holding):
            if i == len(prices):
                return 0
            wait = go(i + 1, holding)
            if holding:
                return max(wait, prices[i] + go(i + 1, False))
            return max(wait, -prices[i] + go(i + 1, True))
        return go(0, False)
```

## Approach 1: Sum of positive daily changes
**Idea.** Collect every rise. Greedy is taught on Day 32.

**Why it works.** Any plan's profit is a sum of daily changes over the days it holds a share, so it is at most the sum of all positive changes. Holding exactly over each rising day achieves that sum [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        return sum(max(0, b - a) for a, b in zip(prices, prices[1:]))
```

## Approach 2: Two-state DP (holding, not holding)
**Idea.** Best profit so far if holding a share and if not, updated each day. State DP is taught on Day 29.

**Why it works.** Each day either keeps the state or switches it (buy or sell); the two values cover every plan's state at that day [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        hold, free = -prices[0], 0
        for p in prices[1:]:
            hold, free = max(hold, free - p), max(free, hold + p)
        return free
```

## Interview choice
Approach 1 with its one-line proof [Likely]; Approach 2 generalises to the cooldown and fee versions (309, 714).
