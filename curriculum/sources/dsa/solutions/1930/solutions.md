# 1930. Unique Length-3 Palindromic Subsequences: solutions

[LeetCode 1930](https://leetcode.com/problems/unique-length-3-palindromic-subsequences/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Set of all qualifying triples.

**Complexity.** Time O(n^3), space O(1) [Certain].

```python
class Solution:
    def countPalindromicSubsequence(self, s: str) -> int:
        n, seen = len(s), set()
        for i in range(n):
            for k in range(i + 2, n):
                if s[i] == s[k]:
                    for j in range(i + 1, k):
                        seen.add(s[i] + s[j])
        return len(seen)
```

## Approach 1: First and last occurrence per letter
**Idea.** Distinct middles between the outermost copies. Sets are taught on Day 3.

**Why it works.** Any palindrome xyx with some occurrence can be realised with the first x and the last x, which leave the widest middle range; conversely each distinct letter in that range gives one. So the count per x is the number of distinct letters strictly between them [Certain].

**Complexity.** Time O(26 · n), space O(26) [Certain].

```python
class Solution:
    def countPalindromicSubsequence(self, s: str) -> int:
        first, last = {}, {}
        for i, c in enumerate(s):
            first.setdefault(c, i)
            last[c] = i
        return sum(len(set(s[first[c] + 1:last[c]])) for c in first)
```

## Interview choice
Approach 1 [Likely].
