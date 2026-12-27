# 647. Palindromic Substrings: solutions

[LeetCode 647](https://leetcode.com/problems/palindromic-substrings/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every substring against its reverse.

**Complexity.** Time O(n^3), space O(n) [Certain].

```python
class Solution:
    def countSubstrings(self, s: str) -> int:
        n = len(s)
        return sum(1 for i in range(n) for j in range(i + 1, n + 1) if s[i:j] == s[i:j][::-1])
```

## Approach 1: Expand around centers
**Idea.** Count successful expansions from each of the 2n − 1 centers. Two pointers are taught on Day 4.

**Why it works.** Every palindrome has exactly one center, and the expansion from that center passes through it, since trimming both ends of a palindrome leaves a palindrome [Certain].

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def countSubstrings(self, s: str) -> int:
        n, count = len(s), 0
        for c in range(2 * n - 1):
            l, r = c // 2, c // 2 + c % 2
            while l >= 0 and r < n and s[l] == s[r]:
                count += 1
                l -= 1
                r += 1
        return count
```

## Approach 2: Interval DP table
**Idea.** `pal[i][j]` from `s[i] == s[j]` and the inner window. Taught on Day 30.

**Why it works.** Same trimming property; filling i from right to left makes the inner window ready [Certain].

**Complexity.** Time O(n^2), space O(n^2) [Certain].

```python
class Solution:
    def countSubstrings(self, s: str) -> int:
        n = len(s)
        pal = [[False] * n for _ in range(n)]
        count = 0
        for i in range(n - 1, -1, -1):
            for j in range(i, n):
                if s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1]):
                    pal[i][j] = True
                    count += 1
        return count
```

## Approach 3: Manacher's algorithm
**Idea.** Compute every center's palindrome radius in O(n) total; a radius r in the separated string contributes ⌈r / 2⌉ palindromes. Beyond the plan's syllabus; worth knowing it exists.

**Why it works.** In "^#a#b#…#$", position i with radius p[i] covers palindromes of the original string of lengths p[i], p[i] − 2, …, which number (p[i] + 1) // 2 [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def countSubstrings(self, s: str) -> int:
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
        return sum((v + 1) // 2 for v in p)
```

## Interview choice
Approach 1 [Likely].
