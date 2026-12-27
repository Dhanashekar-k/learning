# 172. Factorial Trailing Zeroes: solutions

[LeetCode 172](https://leetcode.com/problems/factorial-trailing-zeroes/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Compute n! and strip zeros.

**Complexity.** Time O(n² log n), space O(n log n) [Certain].

```python
class Solution:
    def trailingZeroes(self, n: int) -> int:
        f = 1
        for i in range(2, n + 1):
            f *= i
        z = 0
        while f % 10 == 0:
            f //= 10
            z += 1
        return z
```

## Approach 1: Legendre's formula for the prime 5
**Idea.** Count factors of 5. Number theory is taught on Day 36.

**Why it works.** Trailing zeros = min(factors of 2, factors of 5) in n!, and factors of 2 are at least as many; Legendre's formula counts the 5s [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def trailingZeroes(self, n: int) -> int:
        count = 0
        while n:
            n //= 5
            count += n
        return count
```

## Interview choice
Approach 1 [Likely].
