# Check for Perfect Number: solutions

[Perfect Numbers (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/perfect-numbers3207/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Sum divisors below n.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def isPerfectNumber(self, n: int) -> bool:
        return n > 1 and sum(d for d in range(1, n) if n % d == 0) == n
```

## Approach 1: Divisor pairs up to √n
**Idea.** Pair d with n / d. Taught on Day 36.

**Why it works.** Every divisor d > √n has partner n / d < √n, so each divisor is added exactly once [Certain].

**Complexity.** Time O(√n), space O(1) [Certain].

```python
from math import isqrt

class Solution:
    def isPerfectNumber(self, n: int) -> bool:
        if n == 1:
            return False
        total = 0
        for d in range(1, isqrt(n) + 1):
            if n % d == 0:
                total += d
                if d != n // d:
                    total += n // d
        return total - n == n
```

## Interview choice
Approach 1 [Likely].
