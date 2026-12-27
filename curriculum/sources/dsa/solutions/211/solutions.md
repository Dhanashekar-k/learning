# 211. Design Add and Search Words Data Structure: solutions

[LeetCode 211](https://leetcode.com/problems/design-add-and-search-words-data-structure/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Compare the pattern with every stored word.

**Complexity.** Time O(N·L) per search, space O(N·L) [Certain].

```python
class WordDictionary:
    def __init__(self):
        self.words = []

    def addWord(self, word: str) -> None:
        self.words.append(word)

    def search(self, word: str) -> bool:
        return any(len(w) == len(word) and all(p in (".", c) for p, c in zip(word, w)) for w in self.words)
```

## Approach 1: Trie with DFS on dots
**Idea.** Letters follow one child; dots try all children. Taught on Day 26.

**Why it works.** A word matches the pattern exactly when its trie path agrees with the pattern at every fixed letter, has the same length, and ends on a marked node; the DFS explores exactly the paths that agree so far [Certain].

**Complexity.** Time O(L) per add, O(26^d · L) per search with d dots; space O(total characters) [Certain].

```python
class WordDictionary:
    def __init__(self):
        self.root = {}

    def addWord(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True

    def search(self, word: str) -> bool:
        def dfs(node, i):
            if i == len(word):
                return "$" in node
            ch = word[i]
            if ch == ".":
                return any(dfs(child, i + 1) for key, child in node.items() if key != "$")
            return ch in node and dfs(node[ch], i + 1)

        return dfs(self.root, 0)
```

## Approach 2: Words bucketed by length
**Idea.** Store words in sets keyed by length. A pattern without dots is a set lookup; with dots, compare against words of that length only.

**Why it works.** Only same-length words can match; the dot-free case is exact membership [Certain].

**Complexity.** Time O(L) per add (hashing), O(L) per search without dots and O(B·L) with dots for B words of that length; space O(N·L) [Certain]. Simple and fast when lengths are spread out.

```python
from collections import defaultdict

class WordDictionary:
    def __init__(self):
        self.by_len = defaultdict(set)

    def addWord(self, word: str) -> None:
        self.by_len[len(word)].add(word)

    def search(self, word: str) -> bool:
        bucket = self.by_len.get(len(word))
        if not bucket:
            return False
        if "." not in word:
            return word in bucket
        return any(all(p in (".", c) for p, c in zip(word, w)) for w in bucket)
```

## Interview choice
Approach 1 [Likely]; it is the intended trie exercise. Approach 2 is a reasonable pragmatic answer to mention.
