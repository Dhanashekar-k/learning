# Frog jump with K distances: solutions

[Frog jump with K distances (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/frog-jump-with-k-distances?category=1d-dp&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Recursion over the last jump.

**Complexity.** Time exponential, space O(n) [Certain].

```python
class Solution:
    def frogJump(self, heights: List[int], k: int) -> int:
        def f(i):
            if i == 0:
                return 0
            return min(f(i - j) + abs(heights[i] - heights[i - j]) for j in range(1, min(k, i) + 1))
        return f(len(heights) - 1)
```

## Approach 1: Table DP over the last jump
**Idea.** dp over stones. Taught on Day 29.

**Why it works.** The last jump into i has some length j ≤ k, and the prefix before it must be optimal for i − j [Certain].

**Complexity.** Time O(n · k), space O(n) [Certain].

```python
class Solution:
    def frogJump(self, heights: List[int], k: int) -> int:
        n = len(heights)
        dp = [0] * n
        for i in range(1, n):
            h = heights[i]
            dp[i] = min(dp[i - j] + abs(h - heights[i - j]) for j in range(1, min(k, i) + 1))
        return dp[-1]
```

## Interview choice
Approach 1 [Likely].
