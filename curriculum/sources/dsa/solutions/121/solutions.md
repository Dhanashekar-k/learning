# 121. Best Time to Buy and Sell Stock: solutions

[LeetCode 121](https://leetcode.com/problems/best-time-to-buy-and-sell-stock/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every buy day with every later sell day.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        best = 0
        for i in range(len(prices)):
            for j in range(i + 1, len(prices)):
                best = max(best, prices[j] - prices[i])
        return best
```

## Approach 1: Running minimum
**Idea.** Sell today against the cheapest earlier day.

**Why it works.** For a fixed sell day j, the profit prices[j] − prices[i] is largest when prices[i] is the minimum over i < j; the running minimum holds exactly that value [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        low, best = prices[0], 0
        for p in prices:
            if p - low > best:
                best = p - low
            if p < low:
                low = p
        return best
```

## Approach 2: Kadane on daily differences
**Idea.** A buy at i and sell at j earns the sum of the day-to-day changes between them; the best is the maximum subarray sum of the differences, floored at 0. Kadane's algorithm is taught on Day 30.

**Why it works.** prices[j] − prices[i] telescopes into the sum of differences d[i+1..j], so maximising profit is maximising a contiguous sum of d [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        cur = best = 0
        for a, b in zip(prices, prices[1:]):
            cur = max(0, cur + b - a)
            best = max(best, cur)
        return best
```

## Interview choice
Approach 1 [Likely]; Approach 2 shows the link to Maximum Subarray if asked.
