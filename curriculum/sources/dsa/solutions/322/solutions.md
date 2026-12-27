# 322. Coin Change: solutions

[LeetCode 322](https://leetcode.com/problems/coin-change/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Choose a count for each coin type in turn.

**Complexity.** Time O(∏(amount / c_i + 1)), space O(k) [Certain].

```python
class Solution:
    def coinChange(self, coins: List[int], amount: int) -> int:
        best = float("inf")

        def go(i, left, used):
            nonlocal best
            if left == 0:
                best = min(best, used)
                return
            if i == len(coins):
                return
            for cnt in range(left // coins[i] + 1):
                go(i + 1, left - cnt * coins[i], used + cnt)

        go(0, amount, 0)
        return -1 if best == float("inf") else best
```

## Approach 1: Bottom-up DP over amounts
**Idea.** Fewest coins for every amount from 0 up. Taught on Day 29.

**Why it works.** An optimal multiset for amount a > 0 has some last coin c; removing it leaves an optimal multiset for a − c (otherwise a better one for a − c plus c would beat it). So dp[a] = 1 + min over c of dp[a − c] [Certain].

**Complexity.** Time O(amount · k), space O(amount) [Certain].

```python
class Solution:
    def coinChange(self, coins: List[int], amount: int) -> int:
        INF = amount + 1
        dp = [0] + [INF] * amount
        for a in range(1, amount + 1):
            for c in coins:
                if c <= a and dp[a - c] + 1 < dp[a]:
                    dp[a] = dp[a - c] + 1
        return dp[amount] if dp[amount] <= amount else -1
```

## Approach 2: BFS over amounts
**Idea.** Each coin is an edge from amount x to x + c; the fewest coins is the shortest path from 0 to amount. BFS is taught on Day 23.

**Why it works.** All edges have weight 1, so BFS reaches each amount first at its minimum coin count [Certain].

**Complexity.** Time O(amount · k), space O(amount) [Certain].

```python
from collections import deque

class Solution:
    def coinChange(self, coins: List[int], amount: int) -> int:
        if amount == 0:
            return 0
        dist = [-1] * (amount + 1)
        dist[0] = 0
        q = deque([0])
        while q:
            x = q.popleft()
            for c in coins:
                y = x + c
                if y <= amount and dist[y] < 0:
                    dist[y] = dist[x] + 1
                    if y == amount:
                        return dist[y]
                    q.append(y)
        return -1
```

## Interview choice
Approach 1 [Likely]; open with the greedy counterexample to justify DP.
