# 131. Palindrome Partitioning: solutions

[LeetCode 131](https://leetcode.com/problems/palindrome-partitioning/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Outputs may be in any order; the checker compares them sorted.

## Brute force
**Idea.** Each of the n − 1 gaps is cut or not; keep the splits whose pieces are palindromes.

**Complexity.** Time O(n·2^n), space O(n) besides the output [Certain].

```python
class Solution:
    def partition(self, s: str) -> List[List[str]]:
        n, out = len(s), []
        for mask in range(1 << (n - 1)):
            pieces, start = [], 0
            for i in range(n - 1):
                if mask >> i & 1:
                    pieces.append(s[start:i + 1])
                    start = i + 1
            pieces.append(s[start:])
            if all(p == p[::-1] for p in pieces):
                out.append(pieces)
        return out
```

## Approach 1: Backtracking over palindromic prefixes
**Idea.** Choose the next piece among palindromic prefixes of the rest. Taught on Day 20.

**Why it works.** Every valid partition is a sequence of palindromic pieces; the search enumerates exactly those sequences, each once, because each step fixes the next piece's end [Certain].

**Complexity.** Time O(n·2^n) worst case (`"aaa..."`), space O(n) besides the output [Certain].

```python
class Solution:
    def partition(self, s: str) -> List[List[str]]:
        out, path = [], []

        def go(start):
            if start == len(s):
                out.append(path[:])
                return
            for end in range(start, len(s)):
                piece = s[start:end + 1]
                if piece == piece[::-1]:
                    path.append(piece)
                    go(end + 1)
                    path.pop()

        go(0)
        return out
```

## Approach 2: Backtracking with a precomputed palindrome table
**Idea.** Fill `pal[i][j]` (is `s[i..j]` a palindrome) once, from shorter to longer ranges, then backtrack using O(1) checks. DP tables are taught from Day 29.

**Why it works.** `s[i..j]` is a palindrome exactly when its ends match and `s[i+1..j−1]` is one (or the range has length at most 2) [Certain].

**Complexity.** Time O(n^2) for the table plus O(n·2^n) for the output, space O(n^2) [Certain].

```python
class Solution:
    def partition(self, s: str) -> List[List[str]]:
        n = len(s)
        pal = [[False] * n for _ in range(n)]
        for i in range(n - 1, -1, -1):
            for j in range(i, n):
                pal[i][j] = s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1])
        out, path = [], []

        def go(start):
            if start == n:
                out.append(path[:])
                return
            for end in range(start, n):
                if pal[start][end]:
                    path.append(s[start:end + 1])
                    go(end + 1)
                    path.pop()

        go(0)
        return out
```

## Interview choice
Approach 1 [Likely], then mention the table as the optimisation for the checks.
