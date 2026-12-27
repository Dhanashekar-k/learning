# Print all primes till N: solutions

[Print all primes till N (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/print-all-primes-till-n?category=sieve-of-eratosthenes&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Trial division for each number.

**Complexity.** Time O(n √n), space O(π(n)) [Certain].

```python
class Solution:
    def primeTillN(self, n: int) -> List[int]:
        out = []
        for x in range(2, n + 1):
            d = 2
            while d * d <= x and x % d:
                d += 1
            if d * d > x:
                out.append(x)
        return out
```

## Approach 1: Sieve of Eratosthenes
**Idea.** Cross out multiples from p². Taught on Day 36.

**Why it works.** Each composite's smallest prime factor p satisfies p² ≤ c, so c is crossed when p is processed [Certain].

**Complexity.** Time O(n log log n), space O(n) [Certain].

```python
class Solution:
    def primeTillN(self, n: int) -> List[int]:
        if n < 2:
            return []
        is_p = bytearray([1]) * (n + 1)
        is_p[0] = is_p[1] = 0
        p = 2
        while p * p <= n:
            if is_p[p]:
                is_p[p * p::p] = bytes(len(range(p * p, n + 1, p)))
            p += 1
        return [i for i in range(n + 1) if is_p[i]]
```

## Interview choice
Approach 1 [Likely].
