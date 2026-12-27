# 1690. Stone Game VII: solutions

[LeetCode 1690](https://leetcode.com/problems/stone-game-vii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Difference-minimax over every move sequence.

**Complexity.** Time O(2^n), space O(n) [Certain].

```python
class Solution:
    def stoneGameVII(self, stones: List[int]) -> int:
        def go(i, j, total):
            if i == j:
                return 0
            return max(total - stones[i] - go(i + 1, j, total - stones[i]),
                       total - stones[j] - go(i, j - 1, total - stones[j]))
        return go(0, len(stones) - 1, sum(stones))
```

## Approach 1: Bottom-up interval DP on the difference
**Idea.** The mover's best advantage per interval, with a 1-D rolling array. Interval DP is taught on Day 43.

**Why it works.** After the mover takes an end and scores the remaining sum S', the opponent becomes the mover on the remaining interval and achieves advantage dp' over the original mover, so the mover's advantage is S' − dp'. Maximising over the two ends gives the optimum; both players use the same rule, which is exactly the zero-sum minimax on the difference [Certain]. The rolling array works because row i only reads row i + 1 (dp[j] before update) and the current row (dp[j − 1]).

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def stoneGameVII(self, stones: List[int]) -> int:
        n = len(stones)
        pre = [0]
        for x in stones:
            pre.append(pre[-1] + x)
        dp = [0] * n
        for i in range(n - 2, -1, -1):
            for j in range(i + 1, n):
                take_left = pre[j + 1] - pre[i + 1] - dp[j]
                take_right = pre[j] - pre[i] - dp[j - 1]
                dp[j] = take_left if take_left > take_right else take_right
        return dp[n - 1]
```

## Interview choice
Approach 1 [Likely]; derive the difference recurrence before coding.
