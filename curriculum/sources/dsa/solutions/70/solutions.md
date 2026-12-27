# 70. Climbing Stairs: solutions

[LeetCode 70](https://leetcode.com/problems/climbing-stairs/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Split by the last move: ways(k) = ways(k − 1) + ways(k − 2).

**Complexity.** Time O(φ^n), space O(n) recursion [Certain].

```python
class Solution:
    def climbStairs(self, n: int) -> int:
        def ways(k):
            return 1 if k <= 1 else ways(k - 1) + ways(k - 2)
        return ways(n)
```

## Approach 1: Memoised recursion
**Idea.** The same recurrence, but each k is computed once. Taught on Day 29.

**Why it works.** ways(k) depends only on k, so caching it changes nothing but the number of calls, which becomes n + 1 [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from functools import cache

class Solution:
    def climbStairs(self, n: int) -> int:
        @cache
        def ways(k):
            return 1 if k <= 1 else ways(k - 1) + ways(k - 2)
        return ways(n)
```

## Approach 2: Bottom-up with two variables
**Idea.** Only the last two values are needed.

**Why it works.** Invariant: before each iteration `(a, b) = (ways(k − 1), ways(k))`; the update produces `(ways(k), ways(k + 1))` [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def climbStairs(self, n: int) -> int:
        a, b = 1, 1
        for _ in range(n - 1):
            a, b = b, a + b
        return b
```

## Approach 3: Matrix power
**Idea.** `[[1, 1], [1, 0]]^k` holds consecutive Fibonacci numbers; square-and-multiply gives the answer in O(log n) multiplications. Fast exponentiation is taught on Day 15.

**Why it works.** `[[1, 1], [1, 0]] · [ways(k), ways(k − 1)]^T = [ways(k + 1), ways(k)]^T`, so the n-th power applied to `[ways(1), ways(0)] = [1, 1]` gives ways(n + 1) on top and ways(n) below [Certain].

**Complexity.** Time O(log n) matrix multiplications, space O(1) [Certain].

```python
class Solution:
    def climbStairs(self, n: int) -> int:
        def mul(A, B):
            return [[A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]],
                    [A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]]]
        R, M, k = [[1, 0], [0, 1]], [[1, 1], [1, 0]], n
        while k:
            if k & 1:
                R = mul(R, M)
            M = mul(M, M)
            k >>= 1
        return R[1][0] + R[1][1]
```

## Interview choice
Approach 2 [Likely]; mention Approach 3 only if asked for sub-linear time.
