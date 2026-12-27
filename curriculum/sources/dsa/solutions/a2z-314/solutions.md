# Wildcard matching: solutions

[Wildcard Matching (LeetCode 44, Striver A2Z item)](https://leetcode.com/problems/wildcard-matching/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Plain recursion.

**Complexity.** Time exponential, space O(|s| + |p|) [Certain].

```python
class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        def m(i, j):
            if j == len(p):
                return i == len(s)
            if p[j] == "*":
                return m(i, j + 1) or (i < len(s) and m(i + 1, j))
            return i < len(s) and (p[j] == "?" or p[j] == s[i]) and m(i + 1, j + 1)
        return m(0, 0)
```

## Approach 1: Suffix DP with one row
**Idea.** Table over (i, j), filled from the end. Taught on Day 30.

**Why it works.** Each cell applies the same case split as the recursion to already-computed cells, so it equals the recursion's answer [Certain].

**Complexity.** Time O(|s| · |p|), space O(|p|) [Certain].

```python
class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        n, m = len(s), len(p)
        nxt = [False] * (m + 1)
        nxt[m] = True
        for j in range(m - 1, -1, -1):
            nxt[j] = p[j] == "*" and nxt[j + 1]
        for i in range(n - 1, -1, -1):
            cur = [False] * (m + 1)
            c = s[i]
            for j in range(m - 1, -1, -1):
                pj = p[j]
                if pj == "*":
                    cur[j] = cur[j + 1] or nxt[j]
                elif pj == "?" or pj == c:
                    cur[j] = nxt[j + 1]
            nxt = cur
        return nxt[0]
```

## Approach 2: Greedy with backtracking to the last star
**Idea.** Match greedily; on failure, let the most recent star absorb one more character. A two-pointer technique (Day 4) with a correctness argument specific to this problem.

**Why it works.** Only the last star matters for backtracking: any match that needs an earlier star to absorb more can be rearranged so the later star absorbs it instead, since the text between them matched literally [Likely].

**Complexity.** Time O(|s| · |p|) worst case, usually near linear; space O(1) [Certain].

```python
class Solution:
    def isMatch(self, s: str, p: str) -> bool:
        i = j = 0
        star, mark = -1, 0
        while i < len(s):
            if j < len(p) and (p[j] == "?" or p[j] == s[i]):
                i += 1
                j += 1
            elif j < len(p) and p[j] == "*":
                star, mark = j, i
                j += 1
            elif star != -1:
                mark += 1
                i = mark
                j = star + 1
            else:
                return False
        while j < len(p) and p[j] == "*":
            j += 1
        return j == len(p)
```

## Interview choice
Approach 1 is the safe interview answer; Approach 2 if asked for O(1) space [Likely].
