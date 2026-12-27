# 5. Longest Palindromic Substring: solutions

[LeetCode 5](https://leetcode.com/problems/longest-palindromic-substring/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Any longest palindrome is accepted; the checker verifies that the answer is a palindromic substring of maximum length.

## Brute force
**Idea.** Every substring, longest first.

**Complexity.** Time O(n^3), space O(n) for the slices [Certain].

```python
class Solution:
    def longestPalindrome(self, s: str) -> str:
        n = len(s)
        for length in range(n, 0, -1):
            for i in range(n - length + 1):
                t = s[i:i + length]
                if t == t[::-1]:
                    return t
        return ""
```

## Approach 1: Expand around every center
**Idea.** 2n − 1 centers; expand while the ends match. Two pointers are taught on Day 4.

**Why it works.** A palindrome stays a palindrome when both ends are trimmed, so every palindrome is reached by expanding from its center; expansion from a center stops exactly at the longest palindrome with that center [Certain].

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def longestPalindrome(self, s: str) -> str:
        n, lo, hi = len(s), 0, 1

        def expand(l, r):
            while l >= 0 and r < n and s[l] == s[r]:
                l -= 1
                r += 1
            return l + 1, r

        for i in range(n):
            for l, r in (expand(i, i), expand(i, i + 1)):
                if r - l > hi - lo:
                    lo, hi = l, r
        return s[lo:hi]
```

## Approach 2: Interval DP table
**Idea.** `pal[i][j]` is true when `s[i] == s[j]` and `pal[i + 1][j − 1]` (or the window is at most 2 long); fill by increasing i from the right. Taught on Day 30.

**Why it works.** The inner window is shorter, so its value is ready when needed; the definition matches the trimming property [Certain].

**Complexity.** Time O(n^2), space O(n^2) [Certain].

```python
class Solution:
    def longestPalindrome(self, s: str) -> str:
        n = len(s)
        pal = [[False] * n for _ in range(n)]
        lo, hi = 0, 1
        for i in range(n - 1, -1, -1):
            for j in range(i, n):
                if s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1]):
                    pal[i][j] = True
                    if j + 1 - i > hi - lo:
                        lo, hi = i, j + 1
        return s[lo:hi]
```

## Approach 3: Manacher's algorithm
**Idea.** Insert separators so every palindrome has odd length, then reuse the mirror of each position inside the rightmost palindrome found so far to skip comparisons. Beyond the plan's syllabus; worth knowing that it exists.

**Why it works.** Inside a palindrome centred at c reaching r, position i mirrors 2c − i, so its radius is at least min(radius[2c − i], r − i); only characters beyond r are compared, and r only moves right [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def longestPalindrome(self, s: str) -> str:
        t = "^#" + "#".join(s) + "#$"
        p = [0] * len(t)
        c = r = 0
        for i in range(1, len(t) - 1):
            if i < r:
                p[i] = min(r - i, p[2 * c - i])
            while t[i + p[i] + 1] == t[i - p[i] - 1]:
                p[i] += 1
            if i + p[i] > r:
                c, r = i, i + p[i]
        k = max(range(len(p)), key=p.__getitem__)
        start = (k - p[k]) // 2
        return s[start:start + p[k]]
```

## Interview choice
Approach 1 [Likely]: O(1) space and short; mention Manacher only if asked for linear time.
