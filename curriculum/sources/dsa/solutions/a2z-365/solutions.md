# Check for Prime Number: solutions

[Prime Number (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/prime-number2314/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Trial division to n − 1.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def isPrime(self, n: int) -> bool:
        return n >= 2 and all(n % d for d in range(2, n))
```

## Approach 1: Trial division to √n
**Idea.** Stop at the square root. Taught on Day 36.

**Why it works.** If n = a · b with a ≤ b then a ≤ √n, so a composite has a divisor in the tested range [Certain].

**Complexity.** Time O(√n), space O(1) [Certain].

```python
class Solution:
    def isPrime(self, n: int) -> bool:
        if n < 2:
            return False
        d = 2
        while d * d <= n:
            if n % d == 0:
                return False
            d += 1
        return True
```

## Approach 2: Deterministic Miller-Rabin
**Idea.** Strong-pseudoprime test with fixed bases. Not in the plan; worth knowing for large n.

**Why it works.** For n < 3.3 · 10^24, testing the first 12 primes as bases is deterministic (no composite passes all of them) [Certain].

**Complexity.** Time O(log³ n) with schoolbook multiplication, space O(1) [Certain].

```python
class Solution:
    def isPrime(self, n: int) -> bool:
        if n < 2:
            return False
        bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
        for p in bases:
            if n % p == 0:
                return n == p
        d, s = n - 1, 0
        while d % 2 == 0:
            d //= 2
            s += 1
        for a in bases:
            x = pow(a, d, n)
            if x in (1, n - 1):
                continue
            for _ in range(s - 1):
                x = x * x % n
                if x == n - 1:
                    break
            else:
                return False
        return True
```

## Interview choice
Approach 1 in interviews; Approach 2 when n is huge [Likely].
