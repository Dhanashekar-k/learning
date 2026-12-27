# 204. Count Primes: solutions

[LeetCode 204](https://leetcode.com/problems/count-primes/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Trial division up to √k for every k.

**Complexity.** Time O(n √n), space O(1) [Certain].

```python
class Solution:
    def countPrimes(self, n: int) -> int:
        count = 0
        for k in range(2, n):
            d = 2
            while d * d <= k and k % d:
                d += 1
            if d * d > k:
                count += 1
        return count
```

## Approach 1: Sieve of Eratosthenes with bytearray slices
**Idea.** Cross off multiples of each prime from p^2. Taught on Day 36.

**Why it works.** A composite c has a smallest prime factor p ≤ √c, and c ≥ p^2, so it is crossed off when p is processed; a prime is never crossed off because it has no smaller prime factor. Slice assignment does the crossing-off in C [Certain].

**Complexity.** Time O(n log log n), space O(n) bytes [Certain].

```python
class Solution:
    def countPrimes(self, n: int) -> int:
        if n < 3:
            return 0
        is_p = bytearray([1]) * n
        is_p[0] = is_p[1] = 0
        p = 2
        while p * p < n:
            if is_p[p]:
                is_p[p * p::p] = bytes(len(range(p * p, n, p)))
            p += 1
        return sum(is_p)
```

## Approach 2: Odd-only sieve
**Idea.** Store only odd numbers (index i stands for 2i + 1) and add 1 for the prime 2.

**Why it works.** Even numbers above 2 are composite; for an odd prime p, its odd multiples from p^2 are p^2, p^2 + 2p, …, which are every p-th entry in the odd-only array [Certain].

**Complexity.** Time O(n log log n), space O(n / 2) bytes [Certain].

```python
class Solution:
    def countPrimes(self, n: int) -> int:
        if n < 3:
            return 0
        size = n // 2                      # odd numbers 1, 3, ..., < n
        odd = bytearray([1]) * size
        odd[0] = 0                         # 1 is not prime
        i = 1
        while (2 * i + 1) ** 2 < n:
            if odd[i]:
                p = 2 * i + 1
                start = p * p // 2
                odd[start::p] = bytes(len(range(start, size, p)))
            i += 1
        return sum(odd) + 1
```

## Interview choice
Approach 1 [Likely]; know why crossing off starts at p^2.
