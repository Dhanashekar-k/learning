# 983. Minimum Cost For Tickets: solutions

[LeetCode 983](https://leetcode.com/problems/minimum-cost-for-tickets/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** At each uncovered travel day, try each pass.

**Complexity.** Time O(3^n), space O(n) recursion [Certain].

```python
class Solution:
    def mincostTickets(self, days: List[int], costs: List[int]) -> int:
        def go(i):
            if i == len(days):
                return 0
            best = float("inf")
            for length, price in zip((1, 7, 30), costs):
                j = i
                while j < len(days) and days[j] < days[i] + length:
                    j += 1
                best = min(best, price + go(j))
            return best
        return go(0)
```

## Approach 1: DP over calendar days
**Idea.** Cheapest cost to cover travel up to each calendar day. Taught on Day 29.

**Why it works.** On a travel day d, some pass covers d; the cheapest plan uses one that ends on d or later, and the last pass bought can be taken to end exactly at d (shifting a pass later never uncovers earlier days that matter), so the previous state is d − 1, d − 7 or d − 30 [Certain].

**Complexity.** Time O(L) for L = last travel day ≤ 365, space O(L) [Certain].

```python
class Solution:
    def mincostTickets(self, days: List[int], costs: List[int]) -> int:
        travel = set(days)
        last = days[-1]
        dp = [0] * (last + 1)
        for d in range(1, last + 1):
            if d not in travel:
                dp[d] = dp[d - 1]
            else:
                dp[d] = min(dp[d - 1] + costs[0], dp[max(0, d - 7)] + costs[1], dp[max(0, d - 30)] + costs[2])
        return dp[last]
```

## Approach 2: DP over travel days with pointers
**Idea.** `dp[i]` = cheapest cost for days[i:]; for each pass, jump to the first travel day it does not cover, found with a moving pointer or binary search. Binary search is taught on Day 10.

**Why it works.** Same choice as the brute force, cached by index; the next uncovered day depends only on i and the pass length [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from bisect import bisect_left

class Solution:
    def mincostTickets(self, days: List[int], costs: List[int]) -> int:
        n = len(days)
        dp = [0] * (n + 1)
        for i in range(n - 1, -1, -1):
            dp[i] = min(price + dp[bisect_left(days, days[i] + length)]
                        for length, price in zip((1, 7, 30), costs))
        return dp[0]
```

## Interview choice
Approach 1 [Likely]: short, and 365 is small. Approach 2 matters if the calendar were huge.
