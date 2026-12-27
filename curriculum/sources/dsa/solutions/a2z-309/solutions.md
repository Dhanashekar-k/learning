# Longest common substring: solutions

[Longest Common Substring (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/longest-common-substring1452/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Extend from every start pair.

**Complexity.** Time O(n · m · L), space O(1) [Certain].

```python
class Solution:
    def longestCommonSubstr(self, s1: str, s2: str) -> int:
        best = 0
        for i in range(len(s1)):
            for j in range(len(s2)):
                k = 0
                while i + k < len(s1) and j + k < len(s2) and s1[i + k] == s2[j + k]:
                    k += 1
                best = max(best, k)
        return best
```

## Approach 1: Diagonal DP with a rolling row
**Idea.** Longest common suffix ending at each cell. Taught on Day 30.

**Why it works.** A common substring ending at (i, j) extends the one ending at (i − 1, j − 1) exactly when the characters match; every common substring ends somewhere, so the maximum over cells is the answer [Certain].

**Complexity.** Time O(n · m), space O(m) [Certain].

```python
class Solution:
    def longestCommonSubstr(self, s1: str, s2: str) -> int:
        m = len(s2)
        prev = [0] * (m + 1)
        best = 0
        for a in s1:
            cur = [0] * (m + 1)
            for j in range(1, m + 1):
                if a == s2[j - 1]:
                    v = prev[j - 1] + 1
                    cur[j] = v
                    if v > best:
                        best = v
            prev = cur
        return best
```

## Interview choice
Approach 1 [Likely].
