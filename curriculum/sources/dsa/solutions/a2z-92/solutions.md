# Find square root of a number: solutions

[Find square root of a number (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/square-root/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Linear search.

**Complexity.** Time O(√n), space O(1) [Certain].

```python
class Solution:
    def floorSqrt(self, n: int) -> int:
        r = 1
        while (r + 1) * (r + 1) <= n:
            r += 1
        return r
```

## Approach 1: Binary search on the answer
**Idea.** Last r with r² ≤ n. Taught on Day 11.

**Why it works.** The predicate is true for r ≤ ⌊√n⌋ and false beyond [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def floorSqrt(self, n: int) -> int:
        lo, hi = 1, n
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if mid * mid <= n:
                lo = mid
            else:
                hi = mid - 1
        return lo
```

## Interview choice
Approach 1, or math.isqrt [Likely].
