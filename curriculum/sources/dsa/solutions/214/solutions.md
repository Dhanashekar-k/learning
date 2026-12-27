# 214. Shortest Palindrome: solutions

[LeetCode 214](https://leetcode.com/problems/shortest-palindrome/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Longest palindromic prefix by testing lengths from n down.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def shortestPalindrome(self, s: str) -> str:
        for L in range(len(s), -1, -1):
            if s[:L] == s[:L][::-1]:
                return s[L:][::-1] + s
        return s
```

## Approach 1: Prefix function of s + "#" + reverse(s)
**Idea.** The longest border of the combined string is the longest palindromic prefix. Taught on Day 37.

**Why it works.** A border of t is a prefix of s equal to a suffix of reverse(s) (the separator stops it from spanning both halves), and a prefix p of s equals a suffix of reverse(s) exactly when p equals reverse(p). Adding the reverse of the rest in front makes the shortest palindrome, since any palindrome made by prepending must keep a palindromic prefix of s in its centre [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def shortestPalindrome(self, s: str) -> str:
        t = s + "#" + s[::-1]
        pi = [0] * len(t)
        k = 0
        for i in range(1, len(t)):
            while k and t[i] != t[k]:
                k = pi[k - 1]
            if t[i] == t[k]:
                k += 1
            pi[i] = k
        L = pi[-1] if t else 0
        return s[L:][::-1] + s
```

## Approach 2: Rolling hash forwards and backwards
**Idea.** For each prefix length, compare the hash of the prefix read forwards and backwards; keep the longest match and verify it. Rolling hashes are taught on Day 37.

**Why it works.** A prefix is a palindrome exactly when it equals its reverse; equal strings have equal hashes, and checking candidates from the longest down rules out collisions [Likely].

**Complexity.** Expected time O(n), space O(n) [Likely].

```python
class Solution:
    def shortestPalindrome(self, s: str) -> str:
        MOD, B = (1 << 61) - 1, 131
        fwd = bwd = 0
        p = 1
        cands = [0]
        for i, c in enumerate(s):
            v = ord(c)
            fwd = (fwd * B + v) % MOD
            bwd = (bwd + v * p) % MOD
            p = p * B % MOD
            if fwd == bwd:
                cands.append(i + 1)
        for L in reversed(cands):
            if s[:L] == s[:L][::-1]:
                return s[L:][::-1] + s
        return s
```

## Interview choice
Approach 1 [Likely]: deterministic and short once the reduction is stated.
