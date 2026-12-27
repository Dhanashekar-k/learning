# Longest Common Prefix: solutions

[Longest Common Prefix (LeetCode 14, Striver A2Z item)](https://leetcode.com/problems/longest-common-prefix/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Longest prefix of strs[0] that every string starts with.

**Complexity.** Time O(L^2 · k), space O(L) [Certain].

```python
class Solution:
    def longestCommonPrefix(self, strs: List[str]) -> str:
        first = strs[0]
        for length in range(len(first), -1, -1):
            if all(s.startswith(first[:length]) for s in strs):
                return first[:length]
        return ""
```

## Approach 1: Column scan
**Idea.** Compare position i across all strings.

**Why it works.** The prefix of length i + 1 is common exactly when the prefix of length i is common and column i agrees; the first failing column ends it [Certain].

**Complexity.** Time O(S), space O(1) besides the result [Certain].

```python
class Solution:
    def longestCommonPrefix(self, strs: List[str]) -> str:
        first = strs[0]
        for i, c in enumerate(first):
            for s in strs[1:]:
                if i >= len(s) or s[i] != c:
                    return first[:i]
        return first
```

## Approach 2: Compare the smallest and largest strings
**Idea.** In sorted order the common prefix of all equals that of the first and last.

**Why it works.** Any column where the lexicographically smallest and largest agree is shared by every string between them [Certain].

**Complexity.** Time O(S) for min and max, space O(1) [Certain].

```python
class Solution:
    def longestCommonPrefix(self, strs: List[str]) -> str:
        a, b = min(strs), max(strs)
        i = 0
        while i < len(a) and i < len(b) and a[i] == b[i]:
            i += 1
        return a[:i]
```

## Interview choice
Approach 1 [Likely].
