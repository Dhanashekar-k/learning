# Check if a Number is Prime or Not: solutions

[Check if a Number is Prime or Not (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/check-if-a-number-is-prime-or-not?category=basic-recursion&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Trial division to n − 1.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def checkPrime(self, n: int) -> bool:
        return n >= 2 and all(n % d for d in range(2, n))
```

## Approach 1: Trial division by 2, 3 and 6k ± 1
**Idea.** Skip multiples of 2 and 3. Taught on Day 36.

**Why it works.** Every integer is 6k + r with r in 0..5; r = 0, 2, 3, 4 give multiples of 2 or 3, so remaining candidate factors are 6k ± 1, and a composite has one ≤ √n [Certain].

**Complexity.** Time O(√n / 3), space O(1) [Certain].

```python
class Solution:
    def checkPrime(self, n: int) -> bool:
        if n < 2:
            return False
        if n < 4:
            return True
        if n % 2 == 0 or n % 3 == 0:
            return False
        d = 5
        while d * d <= n:
            if n % d == 0 or n % (d + 2) == 0:
                return False
            d += 6
        return True
```

## Interview choice
Approach 1 [Likely].
