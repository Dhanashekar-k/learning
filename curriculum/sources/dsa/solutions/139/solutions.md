# 139. Word Break: solutions

[LeetCode 139](https://leetcode.com/problems/word-break/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every word that is a prefix of the remaining string, recursively.

**Complexity.** Time exponential in n in the worst case, space O(n) recursion [Certain].

```python
class Solution:
    def wordBreak(self, s: str, wordDict: List[str]) -> bool:
        def go(i):
            if i == len(s):
                return True
            return any(s.startswith(w, i) and go(i + len(w)) for w in wordDict)
        return go(0)
```

## Approach 1: DP over prefixes with a word set
**Idea.** Mark every prefix length that can be split; check only the last ≤ L characters. Taught on Day 29.

**Why it works.** A split of s[:i] ends with some word w = s[j:i], and what precedes it is a split of s[:j]; so ok[i] = OR over such j of ok[j]. Words longer than L cannot match, so j ≥ i − L [Certain].

**Complexity.** Time O(n · L^2) character work, space O(n + total word length) [Certain].

```python
class Solution:
    def wordBreak(self, s: str, wordDict: List[str]) -> bool:
        words = set(wordDict)
        L = max(map(len, words))
        n = len(s)
        ok = [True] + [False] * n
        for i in range(1, n + 1):
            for j in range(max(0, i - L), i):
                if ok[j] and s[j:i] in words:
                    ok[i] = True
                    break
        return ok[n]
```

## Approach 2: Memoised recursion
**Idea.** The brute force with a cache on the start index.

**Why it works.** go(i) depends only on i, so each index is solved once; each call tries every word [Certain].

**Complexity.** Time O(n · W · L) for W words, space O(n) [Certain].

```python
from functools import cache

class Solution:
    def wordBreak(self, s: str, wordDict: List[str]) -> bool:
        @cache
        def go(i):
            if i == len(s):
                return True
            return any(s.startswith(w, i) and go(i + len(w)) for w in wordDict)
        return go(0)
```

## Approach 3: DP with a trie walk
**Idea.** From every reachable index, walk a trie of the words along s and mark every index where a word ends. Tries are taught on Day 26.

**Why it works.** Same recurrence, but all words starting at j are found in one walk of at most L characters [Certain].

**Complexity.** Time O(n · L), space O(total word length + n) [Certain].

```python
class Solution:
    def wordBreak(self, s: str, wordDict: List[str]) -> bool:
        root = {}
        for w in wordDict:
            node = root
            for ch in w:
                node = node.setdefault(ch, {})
            node["$"] = True
        n = len(s)
        ok = [True] + [False] * n
        for j in range(n):
            if not ok[j]:
                continue
            node = root
            for i in range(j, n):
                node = node.get(s[i])
                if node is None:
                    break
                if "$" in node:
                    ok[i + 1] = True
        return ok[n]
```

## Interview choice
Approach 1 [Likely]; mention the max-length bound, and Approach 3 if asked to speed it up.
