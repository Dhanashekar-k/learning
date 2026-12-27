# GCD of Two Numbers: solutions

[GCD of two numbers (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/gcd-of-two-numbers3459/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Downward scan.

**Complexity.** Time O(min(a, b)), space O(1) [Certain].

```python
class Solution:
    def gcd(self, a: int, b: int) -> int:
        for d in range(min(a, b), 0, -1):
            if a % d == 0 and b % d == 0:
                return d
        return 1
```

## Approach 1: Euclid's algorithm
**Idea.** Repeated remainders. Taught on Day 36.

**Why it works.** d divides a and b iff it divides b and a − qb = a mod b; the remainders at least halve every two steps, giving the log bound [Certain].

**Complexity.** Time O(log min(a, b)), space O(1) [Certain].

```python
class Solution:
    def gcd(self, a: int, b: int) -> int:
        while b:
            a, b = b, a % b
        return a
```

## Interview choice
Approach 1 [Likely].
