# 2140. Solving Questions With Brainpower: solutions

[LeetCode 2140](https://leetcode.com/problems/solving-questions-with-brainpower/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Solve or skip each question, by plain recursion.

**Complexity.** Time O(2^n), space O(n) recursion [Certain].

```python
class Solution:
    def mostPoints(self, questions: List[List[int]]) -> int:
        def best(i):
            if i >= len(questions):
                return 0
            p, b = questions[i]
            return max(best(i + 1), p + best(i + b + 1))
        return best(0)
```

## Approach 1: Suffix DP from the right
**Idea.** Best score from each question onward. Taught on Day 29.

**Why it works.** At question i you either skip it (then the best from i + 1) or solve it (its points, then the best from i + b + 1); both futures lie to the right and are already computed [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def mostPoints(self, questions: List[List[int]]) -> int:
        n = len(questions)
        dp = [0] * (n + 1)
        for i in range(n - 1, -1, -1):
            p, b = questions[i]
            dp[i] = max(dp[i + 1], p + dp[min(n, i + b + 1)])
        return dp[0]
```

## Approach 2: Push forward from the left
**Idea.** `reach[i]` = best score with question i still available; carry it forward to i + 1 (skip) and to i + b + 1 (solve).

**Why it works.** Every plan is a path of jumps from 0; pushing maxima forward along both kinds of jump covers every path, and positions are final once all smaller indices are processed [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def mostPoints(self, questions: List[List[int]]) -> int:
        n = len(questions)
        reach = [0] * (n + 1)
        for i, (p, b) in enumerate(questions):
            if reach[i] > reach[i + 1]:
                reach[i + 1] = reach[i]
            j = min(n, i + b + 1)
            if reach[i] + p > reach[j]:
                reach[j] = reach[i] + p
        return reach[n]
```

## Interview choice
Approach 1 [Likely]; explain why filling from the right is the natural order.
