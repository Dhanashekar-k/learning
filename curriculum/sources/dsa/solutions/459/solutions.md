# 459. Repeated Substring Pattern: solutions

[LeetCode 459](https://leetcode.com/problems/repeated-substring-pattern/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every proper divisor length.

**Complexity.** Time O(n · d(n)), space O(n) [Certain].

```python
class Solution:
    def repeatedSubstringPattern(self, s: str) -> bool:
        n = len(s)
        return any(n % L == 0 and s[:L] * (n // L) == s for L in range(1, n // 2 + 1))
```

## Approach 1: Prefix function and the smallest period
**Idea.** p = n − π[n − 1] is the smallest period. Taught on Day 37.

**Why it works.** s has period p exactly when it has a border of length n − p, so the longest border gives the smallest period p. If p divides n, s is s[:p] repeated n/p times (and n/p ≥ 2 when the border is non-empty). If p does not divide n, no period divides n: any period q dividing n with q < n would, together with p, give period gcd(p, q) by the periodicity lemma (p + q ≤ n holds since q ≤ n/2 and p ≤ q), and gcd(p, q) ≤ p must equal p, so p divides q and hence n — a contradiction [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def repeatedSubstringPattern(self, s: str) -> bool:
        n = len(s)
        pi = [0] * n
        k = 0
        for q in range(1, n):
            while k and s[q] != s[k]:
                k = pi[k - 1]
            if s[q] == s[k]:
                k += 1
            pi[q] = k
        b = pi[-1]
        return b > 0 and n % (n - b) == 0
```

## Approach 2: s inside (s + s) with the ends trimmed
**Idea.** s is a repetition exactly when it occurs in (s + s)[1:-1].

**Why it works.** An occurrence at offset k in s + s (0 < k < n) means s equals its own rotation by k, so s has period gcd(k, n), a proper divisor of n; conversely a repetition with block length L occurs at offset L [Certain].

**Complexity.** Time O(n) typical with Python's `in`, space O(n) [Likely].

```python
class Solution:
    def repeatedSubstringPattern(self, s: str) -> bool:
        return s in (s + s)[1:-1]
```

## Interview choice
Approach 2 for the one-line answer, Approach 1 to show the period argument [Likely].
