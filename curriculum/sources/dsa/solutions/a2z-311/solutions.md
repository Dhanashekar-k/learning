# Minimum insertions or deletions to convert string A to B: solutions

[Delete Operation for Two Strings (LeetCode 583, Striver A2Z item)](https://leetcode.com/problems/delete-operation-for-two-strings/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Plain recursion on suffixes.

**Complexity.** Time exponential, space O(n + m) [Certain].

```python
class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        def f(i, j):
            if i == len(word1):
                return len(word2) - j
            if j == len(word2):
                return len(word1) - i
            if word1[i] == word2[j]:
                return f(i + 1, j + 1)
            return 1 + min(f(i + 1, j), f(i, j + 1))
        return f(0, 0)
```

## Approach 1: Via the longest common subsequence
**Idea.** Keep an LCS, delete the rest. Taught on Day 30.

**Why it works.** The final common string is a common subsequence; keeping a longest one minimises deletions, which are n − LCS from word1 and m − LCS from word2 [Certain].

**Complexity.** Time O(n · m), space O(m) [Certain].

```python
class Solution:
    def minDistance(self, word1: str, word2: str) -> int:
        m = len(word2)
        prev = [0] * (m + 1)
        for a in word1:
            cur = [0] * (m + 1)
            for j in range(1, m + 1):
                cur[j] = prev[j - 1] + 1 if a == word2[j - 1] else max(prev[j], cur[j - 1])
            prev = cur
        return len(word1) + m - 2 * prev[m]
```

## Interview choice
Approach 1 [Likely].
