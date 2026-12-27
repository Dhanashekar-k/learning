# 1029. Two City Scheduling: solutions

[LeetCode 1029](https://leetcode.com/problems/two-city-scheduling/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every choice of n people for city A.

**Complexity.** Time O(C(2n, n) · n), space O(n) [Certain].

```python
from itertools import combinations

class Solution:
    def twoCitySchedCost(self, costs: List[List[int]]) -> int:
        m = len(costs)
        best = float("inf")
        for group in combinations(range(m), m // 2):
            a = set(group)
            best = min(best, sum(costs[i][0] if i in a else costs[i][1] for i in range(m)))
        return best
```

## Approach 1: Sort by cost difference
**Idea.** Send the n people with the smallest costA − costB to A. Greedy is taught on Day 32.

**Why it works.** total = Σ costB over everyone + Σ (costA − costB) over the people sent to A. The first sum is fixed, so the total is minimised by picking the n smallest differences [Certain].

**Complexity.** Time O(n log n), space O(n) for the sort [Certain].

```python
class Solution:
    def twoCitySchedCost(self, costs: List[List[int]]) -> int:
        order = sorted(costs, key=lambda c: c[0] - c[1])
        n = len(costs) // 2
        return sum(c[0] for c in order[:n]) + sum(c[1] for c in order[n:])
```

## Approach 2: DP over people and the number sent to A
**Idea.** `dp[j]` = minimum cost so far with j people in A; each person goes to A (j + 1) or B (j). DP is taught on Day 29.

**Why it works.** Each assignment is a sequence of choices; the state (people processed, number in A) determines the remaining options [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def twoCitySchedCost(self, costs: List[List[int]]) -> int:
        n = len(costs) // 2
        INF = float("inf")
        dp = [0] + [INF] * n
        for k, (a, b) in enumerate(costs):
            new = [INF] * (n + 1)
            for j in range(min(k, n) + 1):
                if dp[j] == INF:
                    continue
                if k - j < n:
                    new[j] = min(new[j], dp[j] + b)
                if j < n:
                    new[j + 1] = min(new[j + 1], dp[j] + a)
            dp = new
        return dp[n]
```

## Interview choice
Approach 1 [Likely], with the rewriting of the total as its proof.
