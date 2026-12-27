# 1392. Longest Happy Prefix: solutions

[LeetCode 1392](https://leetcode.com/problems/longest-happy-prefix/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try each length from longest to shortest.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def longestPrefix(self, s: str) -> str:
        n = len(s)
        for L in range(n - 1, 0, -1):
            if s[:L] == s[n - L:]:
                return s[:L]
        return ""
```

## Approach 1: Prefix function
**Idea.** The last prefix-function value is the longest border. Taught on Day 37.

**Why it works.** A border of s[:i + 1] minus its last character is a border of s[:i]; so the candidates are the borders of s[:i], tried longest first via k → π[k − 1], and extended when the next character matches. k grows by at most one per step and every fallback shrinks it, so the total work is O(n) [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def longestPrefix(self, s: str) -> str:
        n = len(s)
        pi = [0] * n
        k = 0
        for i in range(1, n):
            while k and s[i] != s[k]:
                k = pi[k - 1]
            if s[i] == s[k]:
                k += 1
            pi[i] = k
        return s[:pi[-1]]
```

## Approach 2: Rolling hash of prefix and suffix
**Idea.** Grow the prefix hash forwards and the suffix hash backwards; remember every length where they agree; return the longest one that verifies. Rolling hashes are taught on Day 37.

**Why it works.** Equal strings have equal hashes, so the true answer is among the candidates; verifying from the longest down removes collisions. With a 61-bit prime modulus collisions are rare, so usually only one verification runs [Likely].

**Complexity.** Expected time O(n), space O(n) for the candidate list [Likely].

```python
class Solution:
    def longestPrefix(self, s: str) -> str:
        n = len(s)
        MOD, B = (1 << 61) - 1, 131
        hp = hs = 0
        p = 1
        cands = []
        for L in range(1, n):
            hp = (hp * B + ord(s[L - 1])) % MOD
            hs = (ord(s[n - L]) * p + hs) % MOD
            p = p * B % MOD
            if hp == hs:
                cands.append(L)
        for L in reversed(cands):
            if s[:L] == s[n - L:]:
                return s[:L]
        return ""
```

## Interview choice
Approach 1 [Likely]: this problem is the prefix function itself.
