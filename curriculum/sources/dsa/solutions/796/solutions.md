# 796. Rotate String: solutions

[LeetCode 796](https://leetcode.com/problems/rotate-string/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every rotation compared with goal.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def rotateString(self, s: str, goal: str) -> bool:
        return len(s) == len(goal) and any(s[k:] + s[:k] == goal for k in range(len(s)))
```

## Approach 1: Search goal in s + s
**Idea.** Equal length and a substring test.

**Why it works.** s + s contains s[k:] + s[:k] starting at index k for every k, and any length-n substring of s + s starts at some k < n (or equals s), so it is a rotation [Certain]. Python's `in` is fast in practice; its worst case is not guaranteed linear [Likely].

**Complexity.** Time O(n) typical, space O(n) [Likely].

```python
class Solution:
    def rotateString(self, s: str, goal: str) -> bool:
        return len(s) == len(goal) and goal in s + s
```

## Approach 2: KMP on s + s
**Idea.** The same test with a guaranteed linear matcher. KMP is taught on Day 37.

**Why it works.** As in Approach 1; KMP finds an occurrence in O(n) [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def rotateString(self, s: str, goal: str) -> bool:
        if len(s) != len(goal):
            return False
        m = len(goal)
        pi = [0] * m
        k = 0
        for q in range(1, m):
            while k and goal[q] != goal[k]:
                k = pi[k - 1]
            if goal[q] == goal[k]:
                k += 1
            pi[q] = k
        j = 0
        for c in s + s:
            while j and c != goal[j]:
                j = pi[j - 1]
            if c == goal[j]:
                j += 1
                if j == m:
                    return True
        return False
```

## Interview choice
Approach 1 [Likely]; mention KMP if asked for a guaranteed bound.
