# Fractional Knapsack: solutions

[Fractional Knapsack (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/fractional-knapsack-1587115620/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

Floats are compared with a 1e-6 tolerance.

## Brute force
**Idea.** Whole-item subsets plus one partial item.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def fractionalKnapsack(self, val: List[int], wt: List[int], capacity: int) -> float:
        n, best = len(val), 0.0
        for mask in range(1 << n):
            w = sum(wt[i] for i in range(n) if mask >> i & 1)
            if w > capacity:
                continue
            v = sum(val[i] for i in range(n) if mask >> i & 1)
            r = capacity - w
            extra = max((val[j] * min(1.0, r / wt[j]) for j in range(n) if not mask >> j & 1), default=0.0)
            best = max(best, v + extra)
        return float(best)
```

## Approach 1: Greedy by value per weight
**Idea.** Fill from the best ratio down. Greedy is taught on Day 32.

**Why it works.** Exchange argument: if an optimal solution used a unit of a lower-ratio item while higher-ratio material remained, swapping that unit would not lower the value; repeating gives the greedy fill [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def fractionalKnapsack(self, val: List[int], wt: List[int], capacity: int) -> float:
        items = sorted(zip(val, wt), key=lambda p: p[0] / p[1], reverse=True)
        total, left = 0.0, capacity
        for v, w in items:
            if left <= 0:
                break
            if w <= left:
                total += v
                left -= w
            else:
                total += v * left / w
                left = 0
        return total
```

## Interview choice
Approach 1 [Likely].
