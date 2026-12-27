# 1052. Grumpy Bookstore Owner: solutions

[LeetCode 1052](https://leetcode.com/problems/grumpy-bookstore-owner/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Evaluate every window position from scratch.

**Complexity.** Time O(n · minutes), space O(1) [Certain].

```python
class Solution:
    def maxSatisfied(self, customers: List[int], grumpy: List[int], minutes: int) -> int:
        n = len(customers)
        base = sum(c for c, g in zip(customers, grumpy) if not g)
        best = 0
        for s in range(n - minutes + 1):
            best = max(best, sum(customers[i] for i in range(s, s + minutes) if grumpy[i]))
        return base + best
```

## Approach 1: Fixed-size sliding window
**Idea.** Base customers plus the best window of rescued customers. Sliding windows are taught on Day 5.

**Why it works.** Non-grumpy minutes count regardless of the window; the window adds exactly the grumpy-minute customers inside it, and the running sum equals that amount for each window position [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxSatisfied(self, customers: List[int], grumpy: List[int], minutes: int) -> int:
        base = window = best = 0
        for i, (c, g) in enumerate(zip(customers, grumpy)):
            if g:
                window += c
            else:
                base += c
            if i >= minutes and grumpy[i - minutes]:
                window -= customers[i - minutes]
            if window > best:
                best = window
        return base + best
```

## Approach 2: Prefix sums of rescued customers
**Idea.** Prefix sums of customers[i]·grumpy[i]; each window is a difference of two prefix sums. Prefix sums are taught on Day 6.

**Why it works.** Σ over [s, s + minutes) equals P[s + minutes] − P[s] [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from itertools import accumulate

class Solution:
    def maxSatisfied(self, customers: List[int], grumpy: List[int], minutes: int) -> int:
        lost = [c * g for c, g in zip(customers, grumpy)]
        P = [0] + list(accumulate(lost))
        base = sum(customers) - P[-1]
        return base + max(P[s + minutes] - P[s] for s in range(len(customers) - minutes + 1))
```

## Interview choice
Approach 1 [Likely].
