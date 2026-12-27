# Count of Prime Numbers till N: solutions

[Count of Prime Numbers till N (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/count-of-prime-numbers-till-n?category=basic-maths&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Trial division for each number.

**Complexity.** Time O(n √n), space O(1) [Certain].

```python
class Solution:
    def countPrimes(self, n: int) -> int:
        def prime(x):
            if x < 2:
                return False
            d = 2
            while d * d <= x:
                if x % d == 0:
                    return False
                d += 1
            return True
        return sum(prime(x) for x in range(n + 1))
```

## Approach 1: Sieve of Eratosthenes
**Idea.** Cross out multiples of each prime. Taught on Day 36.

**Why it works.** Every composite c has a smallest prime factor p ≤ √c and c ≥ p², so it is crossed out when p is processed; primes are never crossed out [Certain].

**Complexity.** Time O(n log log n), space O(n) [Certain].

```python
class Solution:
    def countPrimes(self, n: int) -> int:
        if n < 2:
            return 0
        is_p = bytearray([1]) * (n + 1)
        is_p[0] = is_p[1] = 0
        p = 2
        while p * p <= n:
            if is_p[p]:
                is_p[p * p::p] = bytes(len(range(p * p, n + 1, p)))
            p += 1
        return sum(is_p)
```

## Interview choice
Approach 1 [Likely].
