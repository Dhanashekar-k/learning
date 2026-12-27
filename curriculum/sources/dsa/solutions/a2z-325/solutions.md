# Unbounded knapsack: solutions

[Unbounded knapsack (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/unbounded-knapsack?category=dp-on-subsequences&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Take-or-advance recursion.

**Complexity.** Time exponential, space O(n + W) [Certain].

```python
class Solution:
    def unboundedKnapsack(self, wt: List[int], val: List[int], W: int) -> int:
        def f(i, c):
            if i == len(wt):
                return 0
            best = f(i + 1, c)
            if wt[i] <= c:
                best = max(best, val[i] + f(i, c - wt[i]))
            return best
        return f(0, W)
```

## Approach 1: Capacity row, updated upward
**Idea.** Unbounded knapsack. Taught on Day 31.

**Why it works.** Upward order means best[c − w] may already contain this item, which is exactly 'one more copy'; all multisets are covered [Certain].

**Complexity.** Time O(n · W), space O(W) [Certain].

```python
class Solution:
    def unboundedKnapsack(self, wt: List[int], val: List[int], W: int) -> int:
        best = [0] * (W + 1)
        for w, v in zip(wt, val):
            for c in range(w, W + 1):
                cand = best[c - w] + v
                if cand > best[c]:
                    best[c] = cand
        return best[W]
```

## Interview choice
Approach 1 [Likely].
