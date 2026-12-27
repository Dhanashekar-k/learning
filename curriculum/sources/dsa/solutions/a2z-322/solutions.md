# Rod cutting problem: solutions

[Rod Cutting (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/rod-cutting0840/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Recursion over the first piece.

**Complexity.** Time exponential, space O(n) [Certain].

```python
class Solution:
    def cutRod(self, price: List[int]) -> int:
        def f(L):
            if L == 0:
                return 0
            return max(price[k - 1] + f(L - k) for k in range(1, L + 1))
        return f(len(price))
```

## Approach 1: DP over lengths
**Idea.** Unbounded knapsack with weight = length. Taught on Day 31.

**Why it works.** Some first piece of length k exists in every cutting, and the remainder must be cut optimally [Certain].

**Complexity.** Time O(n²), space O(n) [Certain].

```python
class Solution:
    def cutRod(self, price: List[int]) -> int:
        n = len(price)
        best = [0] * (n + 1)
        for L in range(1, n + 1):
            best[L] = max(price[k - 1] + best[L - k] for k in range(1, L + 1))
        return best[n]
```

## Interview choice
Approach 1 [Likely].
