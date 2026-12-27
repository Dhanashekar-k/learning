# 1922. Count Good Numbers: solutions

[LeetCode 1922](https://leetcode.com/problems/count-good-numbers/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Check every digit string of length n.

**Complexity.** Time O(10^n · n), space O(n) [Certain].

```python
from itertools import product

class Solution:
    def countGoodNumbers(self, n: int) -> int:
        count = 0
        for digits in product(range(10), repeat=n):
            if all((d % 2 == 0) if i % 2 == 0 else d in (2, 3, 5, 7) for i, d in enumerate(digits)):
                count += 1
        return count % (10 ** 9 + 7)
```

## Approach 1: Built-in modular power
**Idea.** 5^⌈n/2⌉ · 4^⌊n/2⌋ mod M with `pow(b, e, M)`.

**Why it works.** Choices at different positions are independent, so counts multiply; `pow` with a modulus performs square-and-multiply with reduction at every step [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def countGoodNumbers(self, n: int) -> int:
        M = 10 ** 9 + 7
        return pow(5, (n + 1) // 2, M) * pow(4, n // 2, M) % M
```

## Approach 2: Hand-written square-and-multiply
**Idea.** The same formula with an explicit fast power. Fast exponentiation is taught on Day 15.

**Why it works.** Invariant: `res · b^e ≡ base^exp (mod M)`; each step either moves one factor of b into res (e odd) or squares b and halves e, keeping the product equal [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def countGoodNumbers(self, n: int) -> int:
        M = 10 ** 9 + 7

        def power(b, e):
            res = 1
            b %= M
            while e:
                if e & 1:
                    res = res * b % M
                b = b * b % M
                e >>= 1
            return res

        return power(5, (n + 1) // 2) * power(4, n // 2) % M
```

## Interview choice
Approach 1 in Python [Likely]; be ready to write Approach 2 when asked to implement the power yourself.
