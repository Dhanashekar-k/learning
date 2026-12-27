# Best time to buy and sell stock III: solutions

[Best Time to Buy and Sell Stock III (LeetCode 123, Striver A2Z item)](https://leetcode.com/problems/best-time-to-buy-and-sell-stock-iii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every split with naive single-transaction bests.

**Complexity.** Time O(n³), space O(1) [Certain].

```python
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        def one(lo, hi):
            best = 0
            for i in range(lo, hi):
                for j in range(i + 1, hi):
                    best = max(best, prices[j] - prices[i])
            return best

        n = len(prices)
        return max(one(0, k + 1) + one(k, n) for k in range(n))
```

## Approach 1: Four-state machine
**Idea.** Running bests for each stage. State-machine DP is taught on Day 33.

**Why it works.** Each state is the best profit for a fixed stage of the at-most-two-transaction process after considering a prefix of days, and each update tries 'act today' against 'carry over' [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxProfit(self, prices: List[int]) -> int:
        b1 = b2 = float("-inf")
        s1 = s2 = 0
        for p in prices:
            b1 = max(b1, -p)
            s1 = max(s1, b1 + p)
            b2 = max(b2, s1 - p)
            s2 = max(s2, b2 + p)
        return s2
```

## Interview choice
Approach 1 [Likely].
