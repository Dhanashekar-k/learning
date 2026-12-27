# 2223. Sum of Scores of Built Strings: solutions

[LeetCode 2223](https://leetcode.com/problems/sum-of-scores-of-built-strings/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Direct comparison per suffix.

**Complexity.** Time O(n²), space O(1) [Certain].

```python
class Solution:
    def sumScores(self, s: str) -> int:
        n, total = len(s), 0
        for i in range(n):
            k = 0
            while i + k < n and s[k] == s[i + k]:
                k += 1
            total += k
        return total
```

## Approach 1: Z-function
**Idea.** Longest common prefix of each suffix with s. Taught on Day 37.

**Why it works.** Inside the Z-box, s[i..r) equals s[i − l..r − l), so z[i − l] (capped at r − i) is a guaranteed match; each extension moves r right, so total work is O(n) [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def sumScores(self, s: str) -> int:
        n = len(s)
        z = [0] * n
        l = r = 0
        for i in range(1, n):
            if i < r:
                z[i] = min(r - i, z[i - l])
            while i + z[i] < n and s[z[i]] == s[i + z[i]]:
                z[i] += 1
            if i + z[i] > r:
                l, r = i, i + z[i]
        return sum(z) + n
```

## Interview choice
Approach 1 [Likely].
