# Find Nth root of a number: solutions

[Find Nth root of a number (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/find-nth-root-of-m5843/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Try x upwards.

**Complexity.** Time O(m^(1/n) · n), space O(1) [Certain].

```python
class Solution:
    def nthRoot(self, n: int, m: int) -> int:
        x = 1
        while x ** n < m:
            x += 1
        return x if x ** n == m else -1
```

## Approach 1: Binary search with a capped power
**Idea.** Search the base. Taught on Day 11.

**Why it works.** x ↦ x^n is strictly increasing for x ≥ 1, so at most one x matches and the comparison tells which side it is on [Certain].

**Complexity.** Time O(n log m), space O(1) [Certain].

```python
class Solution:
    def nthRoot(self, n: int, m: int) -> int:
        def power(x):
            p = 1
            for _ in range(n):
                p *= x
                if p > m:
                    return m + 1
            return p

        lo, hi = 1, m
        while lo <= hi:
            mid = (lo + hi) // 2
            p = power(mid)
            if p == m:
                return mid
            if p < m:
                lo = mid + 1
            else:
                hi = mid - 1
        return -1
```

## Interview choice
Approach 1 [Likely].
