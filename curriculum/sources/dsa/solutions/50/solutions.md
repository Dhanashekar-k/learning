# 50. Pow(x, n): solutions

[LeetCode 50](https://leetcode.com/problems/powx-n/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Results are floats; the checker compares them with a relative tolerance of 1e-6, because at |n| near 2^31 a rounding error made in an early squaring is doubled by each of the roughly 31 later squarings, so two correct methods can differ by up to about 2^31 · 10^-16 ≈ 2·10^-7 relative [Likely].

## Brute force
**Idea.** Multiply |n| times.

**Complexity.** Time O(|n|), space O(1) [Certain].

```python
class Solution:
    def myPow(self, x: float, n: int) -> float:
        result = 1.0
        for _ in range(abs(n)):
            result *= x
        return result if n >= 0 else 1 / result
```

## Approach 1: Recursive fast power
**Idea.** `x^n = (x^(n // 2))^2`, times x if n is odd; one recursive call per halving. Taught on Day 15.

**Why it works.** For e ≥ 1, `x^e = (x^(e // 2))^2 · x^(e mod 2)`. Each call halves e, so there are about log2|n| + 1 calls; a negative n is handled once by the reciprocal [Certain].

**Complexity.** Time O(log |n|), space O(log |n|) stack (at most about 32 frames) [Certain].

```python
class Solution:
    def myPow(self, x: float, n: int) -> float:
        def power(e):
            if e == 0:
                return 1.0
            half = power(e // 2)
            return half * half * (x if e % 2 else 1.0)

        r = power(abs(n))
        return r if n >= 0 else 1 / r
```

## Approach 2: Iterative binary exponentiation
**Idea.** Read the bits of |n| from low to high, squaring the base each step and multiplying it into the result when the bit is set.

**Why it works.** Invariant: `result · base^e = x^|n|` holds before each iteration; the odd step moves one factor of base into result, and squaring base while halving e keeps the product [Certain].

**Complexity.** Time O(log |n|), space O(1) [Certain].

```python
class Solution:
    def myPow(self, x: float, n: int) -> float:
        e, base, result = abs(n), x, 1.0
        while e:
            if e & 1:
                result *= base
            base *= base
            e >>= 1
        return result if n >= 0 else 1 / result
```

## Interview choice
Approach 2 [Likely]; state the invariant `result · base^e = x^|n|`. Mention the n = −2^31 overflow if you would write it in Java or C++ (use a 64-bit copy of n).
