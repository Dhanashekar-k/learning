# Frog Jump: solutions

[Geek Jump (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/geek-jump/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Plain recursion over the last jump.

**Complexity.** Time exponential, space O(n) [Certain].

```python
class Solution:
    def minCost(self, height: List[int]) -> int:
        def f(i):
            if i == 0:
                return 0
            best = f(i - 1) + abs(height[i] - height[i - 1])
            if i > 1:
                best = min(best, f(i - 2) + abs(height[i] - height[i - 2]))
            return best
        return f(len(height) - 1)
```

## Approach 1: Rolling DP
**Idea.** Two variables. Taught on Day 29.

**Why it works.** The last jump into stone i came from i − 1 or i − 2, so f(i) is the better of those two options, each built on an optimal prefix [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def minCost(self, height: List[int]) -> int:
        n = len(height)
        if n == 1:
            return 0
        a, b = 0, abs(height[1] - height[0])
        for i in range(2, n):
            a, b = b, min(b + abs(height[i] - height[i - 1]), a + abs(height[i] - height[i - 2]))
        return b
```

## Interview choice
Approach 1 [Likely].
