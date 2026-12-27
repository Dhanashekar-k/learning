# 28. Find the Index of the First Occurrence in a String: solutions

[LeetCode 28](https://leetcode.com/problems/find-the-index-of-the-first-occurrence-in-a-string/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Compare the needle at every start.

**Complexity.** Time O(n·m), space O(1) [Certain].

```python
class Solution:
    def strStr(self, haystack: str, needle: str) -> int:
        n, m = len(haystack), len(needle)
        for i in range(n - m + 1):
            j = 0
            while j < m and haystack[i + j] == needle[j]:
                j += 1
            if j == m:
                return i
        return -1
```

## Approach 1: KMP with the prefix function
**Idea.** Never re-read the haystack; fall back in the needle using π. Taught on Day 37.

**Why it works.** π[j − 1] is the longest proper prefix of needle[:j] that is also its suffix. When needle[j] mismatches, the longest needle prefix that can still end here is exactly a border of needle[:j], tried longest first, so no occurrence is skipped. Each step either advances i or decreases j, giving O(n + m) [Certain].

**Complexity.** Time O(n + m), space O(m) [Certain].

```python
class Solution:
    def strStr(self, haystack: str, needle: str) -> int:
        m = len(needle)
        pi = [0] * m
        k = 0
        for q in range(1, m):
            while k and needle[q] != needle[k]:
                k = pi[k - 1]
            if needle[q] == needle[k]:
                k += 1
            pi[q] = k
        j = 0
        for i, c in enumerate(haystack):
            while j and c != needle[j]:
                j = pi[j - 1]
            if c == needle[j]:
                j += 1
                if j == m:
                    return i - m + 1
        return -1
```

## Approach 2: Rabin-Karp rolling hash with verification
**Idea.** Compare hashes of each window with the needle's hash; confirm equal hashes character by character. Rolling hashes are taught on Day 37.

**Why it works.** Equal strings have equal hashes, so no match is missed; verification rules out collisions. With a large random-like modulus, collisions are rare, so expected time is O(n + m) [Likely]; the worst case with many collisions is O(n·m) [Certain].

**Complexity.** Expected time O(n + m), space O(1) [Likely].

```python
class Solution:
    def strStr(self, haystack: str, needle: str) -> int:
        n, m = len(haystack), len(needle)
        if m > n:
            return -1
        MOD, B = (1 << 61) - 1, 131
        top = pow(B, m - 1, MOD)
        hn = hw = 0
        for k in range(m):
            hn = (hn * B + ord(needle[k])) % MOD
            hw = (hw * B + ord(haystack[k])) % MOD
        for i in range(n - m + 1):
            if hw == hn and haystack[i:i + m] == needle:
                return i
            if i + m < n:
                hw = ((hw - ord(haystack[i]) * top) * B + ord(haystack[i + m])) % MOD
        return -1
```

## Approach 3: Z-function on needle + separator + haystack
**Idea.** Z[i] = length of the longest common prefix of the string and its suffix at i; a match is a position with Z = m. The Z-function is taught on Day 37.

**Why it works.** With a separator that occurs in neither string, Z values in the haystack part cannot exceed m, and Z = m exactly where the needle occurs [Certain].

**Complexity.** Time O(n + m), space O(n + m) [Certain].

```python
class Solution:
    def strStr(self, haystack: str, needle: str) -> int:
        s = needle + "\x00" + haystack
        m, L = len(needle), len(s)
        z = [0] * L
        l = r = 0
        for i in range(1, L):
            if i < r:
                z[i] = min(r - i, z[i - l])
            while i + z[i] < L and s[z[i]] == s[i + z[i]]:
                z[i] += 1
            if i + z[i] > r:
                l, r = i, i + z[i]
            if i > m and z[i] == m:
                return i - m - 1
        return -1
```

## Interview choice
Approach 1 [Likely] when asked to implement matching; in practice `haystack.find(needle)` is the answer, and saying so first is fine.
