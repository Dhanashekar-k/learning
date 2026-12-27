# 208. Implement Trie (Prefix Tree): solutions

[LeetCode 208](https://leetcode.com/problems/implement-trie-prefix-tree/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** A list of words, scanned on every query.

**Complexity.** Time O(1) per insert, O(N·L) per query; space O(N·L) [Certain].

```python
class Trie:
    def __init__(self):
        self.words = []

    def insert(self, word: str) -> None:
        self.words.append(word)

    def search(self, word: str) -> bool:
        return word in self.words

    def startsWith(self, prefix: str) -> bool:
        return any(w.startswith(prefix) for w in self.words)
```

## Approach 1: Nested dictionaries
**Idea.** Each node is a dict from character to child; the key `"$"` marks a word end. Tries are taught on Day 26.

**Why it works.** Inserting creates the path of the word's characters and marks its end; a query walks the same path. Shared prefixes share nodes [Certain].

**Complexity.** Time O(L) per operation, space O(total characters inserted) [Certain].

```python
class Trie:
    def __init__(self):
        self.root = {}

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = True

    def _walk(self, s):
        node = self.root
        for ch in s:
            if ch not in node:
                return None
            node = node[ch]
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and "$" in node

    def startsWith(self, prefix: str) -> bool:
        return self._walk(prefix) is not None
```

## Approach 2: Node objects with a fixed 26-slot child array
**Idea.** A `Node` class with `__slots__`, a list of 26 children and an `end` flag.

**Why it works.** Same structure as Approach 1 with array indexing instead of hashing [Certain].

**Complexity.** Time O(L) per operation, space O(26 · nodes) [Certain]. The array form is what C++/Java interviews expect; in Python the dict form is usually as fast and smaller.

```python
class Trie:
    class Node:
        __slots__ = ("kids", "end")

        def __init__(self):
            self.kids = [None] * 26
            self.end = False

    def __init__(self):
        self.root = self.Node()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            i = ord(ch) - 97
            if node.kids[i] is None:
                node.kids[i] = self.Node()
            node = node.kids[i]
        node.end = True

    def _walk(self, s):
        node = self.root
        for ch in s:
            node = node.kids[ord(ch) - 97]
            if node is None:
                return None
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and node.end

    def startsWith(self, prefix: str) -> bool:
        return self._walk(prefix) is not None
```

## Interview choice
Approach 1 [Likely] in Python; describe Approach 2 if the interviewer asks about memory layout.
