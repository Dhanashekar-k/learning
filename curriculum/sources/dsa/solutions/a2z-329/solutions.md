# Palindrome partitioning II: solutions

[Palindrome partitioning II](https://leetcode.com/problems/palindrome-partitioning-ii/) (LeetCode 132) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every first palindromic piece, recursively.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def minCut(self, s: str) -> int:
        def go(i):
            if i == len(s):
                return -1
            return min(1 + go(j + 1) for j in range(i, len(s)) if s[i:j + 1] == s[i:j + 1][::-1])
        return go(0)
```

## Approach 1: Palindrome table plus prefix DP
**Idea.** Build pal[j][i] alongside cuts[i]. Palindrome tables are taught on Day 30.

**Why it works.** The last piece of an optimal partition of s[:i+1] is some palindrome s[j..i]; the rest is an optimal partition of s[:j], so cuts[i] = cuts[j − 1] + 1, or 0 when j = 0. pal[j+1][i−1] is computed in an earlier iteration of i, so it is ready [Certain].

**Complexity.** Time O(n^2), space O(n^2) [Certain].

```python
class Solution:
    def minCut(self, s: str) -> int:
        n = len(s)
        pal = [[False] * n for _ in range(n)]
        cuts = [0] * n
        for i in range(n):
            best = i
            for j in range(i, -1, -1):
                if s[j] == s[i] and (i - j < 2 or pal[j + 1][i - 1]):
                    pal[j][i] = True
                    best = 0 if j == 0 else min(best, cuts[j - 1] + 1)
            cuts[i] = best
        return cuts[-1]
```

## Approach 2: Expand around centres with O(n) memory
**Idea.** For each centre, every palindrome s[l..r] found by expansion updates cuts[r] from cuts[l − 1].

**Why it works.** Every palindrome has a centre, so expansion visits every palindromic s[l..r]; processing centres left to right, cuts[l − 1] is final when used because l − 1 < centre and all palindromes ending at or before l − 1 have centres before the current one [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def minCut(self, s: str) -> int:
        n = len(s)
        cuts = list(range(-1, n))          # cuts[i + 1] = fewest cuts for s[:i+1]; cuts[0] = -1
        for c in range(n):
            for l, r in ((c, c), (c, c + 1)):
                while l >= 0 and r < n and s[l] == s[r]:
                    if cuts[l] + 1 < cuts[r + 1]:
                        cuts[r + 1] = cuts[l] + 1
                    l -= 1
                    r += 1
        return cuts[n]
```

## Interview choice
Approach 1 for clarity; Approach 2 if memory is raised [Likely].
