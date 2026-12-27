# 0 and 1 Knapsack: solutions

[0 - 1 Knapsack Problem (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/0-1-knapsack-problem0945/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** All subsets.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def knapsack(self, W: int, val: List[int], wt: List[int]) -> int:
        n, best = len(val), 0
        for m in range(1 << n):
            w = v = 0
            for i in range(n):
                if m >> i & 1:
                    w += wt[i]
                    v += val[i]
            if w <= W:
                best = max(best, v)
        return best
```

## Approach 1: Capacity row, updated downward
**Idea.** Classic 0/1 knapsack. Taught on Day 31.

**Why it works.** best[c − w] before the update excludes the current item, so adding it once is valid; every subset is considered implicitly [Certain].

**Complexity.** Time O(n · W), space O(W) [Certain].

```python
class Solution:
    def knapsack(self, W: int, val: List[int], wt: List[int]) -> int:
        best = [0] * (W + 1)
        for v, w in zip(val, wt):
            for c in range(W, w - 1, -1):
                cand = best[c - w] + v
                if cand > best[c]:
                    best[c] = cand
        return best[W]
```

## Interview choice
Approach 1 [Likely].
