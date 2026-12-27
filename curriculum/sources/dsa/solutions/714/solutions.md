# 714. Best Time to Buy and Sell Stock with Transaction Fee: solutions

[LeetCode 714](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-with-transaction-fee/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every buy/sell/wait choice, fee on each sell.

**Complexity.** Time O(2^n), space O(n) recursion [Certain].

```python
class Solution:
    def maxProfit(self, prices: List[int], fee: int) -> int:
        def go(i, holding):
            if i == len(prices):
                return 0
            wait = go(i + 1, holding)
            if holding:
                return max(wait, prices[i] - fee + go(i + 1, False))
            return max(wait, -prices[i] + go(i + 1, True))
        return go(0, False)
```

## Approach 1: Two-state DP
**Idea.** Best profit holding and not holding, day by day. Taught on Day 33.

**Why it works.** Each day ends holding or not; the only moves are keep, buy (free → hold) and sell with fee (hold → free), so the two maxima follow the recurrences [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxProfit(self, prices: List[int], fee: int) -> int:
        hold, free = -prices[0], 0
        for p in prices[1:]:
            hold, free = max(hold, free - p), max(free, hold + p - fee)
        return free
```

## Approach 2: Greedy with a lowered buy price
**Idea.** Keep an effective buy price; when a price exceeds it by more than the fee, book the profit and set the buy price to `p − fee`, so continuing the rise later costs no second fee.

**Why it works.** It is Approach 1 in disguise, with `profit = free` and `buy = free − hold`. Check the three cases against the DP: if p < buy, the DP buys (hold' = free − p) and does not sell, so buy' = p; if buy ≤ p ≤ buy + fee, neither state changes; if p > buy + fee, the DP sells (free' = free + p − buy − fee) and keeps hold, so buy' = free' − hold = p − fee. The start matches too (free = 0, hold = −prices[0]) [Certain]. Intuitively, buy = p − fee lets a later higher price extend the trade without paying a second fee.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxProfit(self, prices: List[int], fee: int) -> int:
        profit, buy = 0, prices[0]
        for p in prices[1:]:
            if p < buy:
                buy = p
            elif p > buy + fee:
                profit += p - buy - fee
                buy = p - fee
        return profit
```

## Interview choice
Approach 1 [Likely]; it is the template shared by 122, 309 and 714.
