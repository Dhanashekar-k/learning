# 746. Min Cost Climbing Stairs: solutions

[LeetCode 746](https://leetcode.com/problems/min-cost-climbing-stairs/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** From step i, pay cost[i] and try both moves.

**Complexity.** Time O(φ^n), space O(n) recursion [Certain].

```python
class Solution:
    def minCostClimbingStairs(self, cost: List[int]) -> int:
        n = len(cost)

        def best(i):
            if i >= n:
                return 0
            return cost[i] + min(best(i + 1), best(i + 2))

        return min(best(0), best(1))
```

## Approach 1: Bottom-up DP with two variables
**Idea.** Cheapest cost to stand on step i, kept for the last two steps only. Taught on Day 29.

**Why it works.** Any path onto step i arrives from i − 1 or i − 2 and pays cost[i]; the cheapest arrival is the cheaper of the two predecessors plus cost[i]. The top is reached from step n − 1 or n − 2 without paying [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def minCostClimbingStairs(self, cost: List[int]) -> int:
        a, b = cost[0], cost[1]
        for c in cost[2:]:
            a, b = b, c + min(a, b)
        return min(a, b)
```

## Approach 2: Memoised recursion from the top
**Idea.** `top(i)` = cheapest cost to reach position i (not paying for it); `top(i) = min(top(i − 1) + cost[i − 1], top(i − 2) + cost[i − 2])`, `top(0) = top(1) = 0`.

**Why it works.** Position i is entered from i − 1 or i − 2 after paying for that step; caching makes each position computed once [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from functools import cache

class Solution:
    def minCostClimbingStairs(self, cost: List[int]) -> int:
        @cache
        def top(i):
            if i <= 1:
                return 0
            return min(top(i - 1) + cost[i - 1], top(i - 2) + cost[i - 2])
        return top(len(cost))
```

## Interview choice
Approach 1 [Likely]; state what dp[i] means before writing the recurrence.
