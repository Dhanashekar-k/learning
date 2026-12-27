# Assign Cookies: solutions

[Assign Cookies (LeetCode 455, Striver A2Z item)](https://leetcode.com/problems/assign-cookies/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Bipartite matching by augmenting paths.

**Complexity.** Time O(n · m · (n + m)), space O(n · m) [Certain].

```python
class Solution:
    def findContentChildren(self, g: List[int], s: List[int]) -> int:
        owner = [-1] * len(s)

        def augment(i, seen):
            for j in range(len(s)):
                if s[j] >= g[i] and not seen[j]:
                    seen[j] = True
                    if owner[j] < 0 or augment(owner[j], seen):
                        owner[j] = i
                        return True
            return False

        return sum(augment(i, [False] * len(s)) for i in range(len(g)))
```

## Approach 1: Sort and two pointers
**Idea.** Smallest sufficient cookie to the least greedy child. Greedy is taught on Day 32.

**Why it works.** Exchange argument: in an optimal assignment, swapping so the least greedy child gets the smallest sufficient cookie keeps every child content and frees larger cookies, so the greedy choice is safe [Certain].

**Complexity.** Time O(n log n + m log m), space O(1) beyond sorting [Certain].

```python
class Solution:
    def findContentChildren(self, g: List[int], s: List[int]) -> int:
        g, s = sorted(g), sorted(s)
        i = 0
        for size in s:
            if i < len(g) and size >= g[i]:
                i += 1
        return i
```

## Interview choice
Approach 1 [Likely].
