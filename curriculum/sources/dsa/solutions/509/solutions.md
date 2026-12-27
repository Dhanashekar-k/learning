# 509. Fibonacci Number: solutions

[LeetCode 509](https://leetcode.com/problems/fibonacci-number/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Recurse on the definition.

**Complexity.** Time O(φ^n), φ ≈ 1.618 (the call count is 2F(n + 1) − 1), space O(n) stack [Certain].

```python
class Solution:
    def fib(self, n: int) -> int:
        if n < 2:
            return n
        return self.fib(n - 1) + self.fib(n - 2)
```

## Approach 1: Memoised recursion
**Idea.** Same recursion, but remember each F(k) the first time it is computed. Taught on Day 15.

**Why it works.** Each F(k) for k ≤ n is computed once and then looked up, so the call tree collapses to a path [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def fib(self, n: int) -> int:
        memo = {0: 0, 1: 1}

        def f(k):
            if k not in memo:
                memo[k] = f(k - 1) + f(k - 2)
            return memo[k]

        return f(n)
```

## Approach 2: Iterate with two variables
**Idea.** Walk up from (F(0), F(1)), keeping only the last two values.

**Why it works.** Invariant: after i steps, `(a, b) = (F(i), F(i + 1))` [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def fib(self, n: int) -> int:
        a, b = 0, 1
        for _ in range(n):
            a, b = b, a + b
        return a
```

## Approach 3: Fast doubling
**Idea.** Use `F(2k) = F(k)·(2F(k + 1) − F(k))` and `F(2k + 1) = F(k)^2 + F(k + 1)^2`, recursing on n // 2 (the same halving as fast power in Pow(x, n)).

**Why it works.** Both identities follow from the matrix form `[[1, 1], [1, 0]]^k = [[F(k + 1), F(k)], [F(k), F(k − 1)]]` by squaring [Certain].

**Complexity.** Time O(log n) arithmetic operations, space O(log n) stack [Certain]. Irrelevant at n ≤ 30; it matters for huge n or "F(n) mod p" variants.

```python
class Solution:
    def fib(self, n: int) -> int:
        def pair(k):                      # returns (F(k), F(k + 1))
            if k == 0:
                return 0, 1
            a, b = pair(k // 2)
            c = a * (2 * b - a)
            d = a * a + b * b
            return (d, c + d) if k % 2 else (c, d)

        return pair(n)[0]
```

## Interview choice
Approach 2 [Likely], after showing the call tree of the brute force and naming memoisation as the bridge. Mention Approach 3 for large n.
