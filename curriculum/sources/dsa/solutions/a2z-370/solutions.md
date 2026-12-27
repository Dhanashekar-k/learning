# Divisors of a Number: solutions

[All divisors of a Number (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/all-divisors-of-a-number/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Test every d up to n.

**Complexity.** Time O(n), space O(d(n)) [Certain].

```python
class Solution:
    def divisors(self, n: int) -> List[int]:
        return [d for d in range(1, n + 1) if n % d == 0]
```

## Approach 1: Divisor pairs with two lists
**Idea.** Small half ascending, large half descending. Taught on Day 36.

**Why it works.** Each divisor d > √n is n / e for a unique e < √n, so the two lists together hold every divisor once and are already ordered [Certain].

**Complexity.** Time O(√n), space O(d(n)) [Certain].

```python
from math import isqrt

class Solution:
    def divisors(self, n: int) -> List[int]:
        small, large = [], []
        for d in range(1, isqrt(n) + 1):
            if n % d == 0:
                small.append(d)
                if d != n // d:
                    large.append(n // d)
        return small + large[::-1]
```

## Interview choice
Approach 1 [Likely].
