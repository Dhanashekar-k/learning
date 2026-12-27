# 290. Word Pattern: solutions

[LeetCode 290](https://leetcode.com/problems/word-pattern/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every pair of positions agrees on equal versus different.

**Complexity.** Time O(k^2 · L), space O(k) [Certain].

```python
class Solution:
    def wordPattern(self, pattern: str, s: str) -> bool:
        words = s.split()
        if len(words) != len(pattern):
            return False
        k = len(words)
        return all((pattern[i] == pattern[j]) == (words[i] == words[j]) for i in range(k) for j in range(i + 1, k))
```

## Approach 1: Two maps
**Idea.** Letter→word and word→letter maps. Hash maps are taught on Day 3.

**Why it works.** A consistent bijection exists exactly when neither map ever receives a conflicting entry [Certain].

**Complexity.** Time O(len(s)), space O(k) [Certain].

```python
class Solution:
    def wordPattern(self, pattern: str, s: str) -> bool:
        words = s.split()
        if len(words) != len(pattern):
            return False
        to_word, to_char = {}, {}
        for c, w in zip(pattern, words):
            if to_word.get(c, w) != w or to_char.get(w, c) != c:
                return False
            to_word[c] = w
            to_char[w] = c
        return True
```

## Interview choice
Approach 1 [Likely].
