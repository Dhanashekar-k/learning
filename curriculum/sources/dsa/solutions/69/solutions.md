# 69. Sqrt(x): solutions

[LeetCode 69](https://leetcode.com/problems/sqrtx/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Linear search.

**Complexity.** Time O(√x), space O(1) [Certain].

```python
class Solution:
    def mySqrt(self, x: int) -> int:
        r = 0
        while (r + 1) * (r + 1) <= x:
            r += 1
        return r
```

## Approach 1: Binary search for the last r with r² ≤ x
**Idea.** Boundary search. Taught on Day 10.

**Why it works.** r² ≤ x holds for r = 0..⌊√x⌋ and fails after, so the last true is the answer; the upper middle guarantees progress [Certain].

**Complexity.** Time O(log x), space O(1) [Certain].

```python
class Solution:
    def mySqrt(self, x: int) -> int:
        lo, hi = 0, x
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if mid * mid <= x:
                lo = mid
            else:
                hi = mid - 1
        return lo
```

## Approach 2: Integer Newton's method
**Idea.** Iterate r = (r + x // r) // 2 from r = x until it stops decreasing.

**Why it works.** For integers this iteration decreases monotonically to ⌊√x⌋ when started above it [Likely]; the checker confirms it on random and boundary inputs.

**Complexity.** Time O(log x) iterations, space O(1) [Likely].

```python
class Solution:
    def mySqrt(self, x: int) -> int:
        if x < 2:
            return x
        r = x
        while r * r > x:
            r = (r + x // r) // 2
        return r
```

## Interview choice
Approach 1 [Likely]; mention math.isqrt as the library answer.
