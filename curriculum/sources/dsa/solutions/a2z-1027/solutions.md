# Trie Implementation and Advanced Operations: solutions

[Trie Implementation and Advanced Operations (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/trie-implementation-and-advanced-operations?category=triessubc&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Counter with prefix scans.

**Complexity.** Time O(W · L) per prefix query, space O(total length) [Certain].

```python
from collections import Counter

class Trie:
    def __init__(self):
        self.c = Counter()

    def insert(self, word: str) -> None:
        self.c[word] += 1

    def countWordsEqualTo(self, word: str) -> int:
        return self.c[word]

    def countWordsStartingWith(self, prefix: str) -> int:
        return sum(v for w, v in self.c.items() if w.startswith(prefix))

    def erase(self, word: str) -> None:
        self.c[word] -= 1
```

## Approach 1: Trie with pass and end counts
**Idea.** Counters on nodes. Tries are taught on Day 26.

**Why it works.** Every stored copy adds 1 to pas on each node of its path and to end at its last node, so a node's pas is the number of copies with that prefix and end the number equal to that word [Certain].

**Complexity.** Time O(L) per call, space O(total inserted length) [Certain].

```python
class _Node:
    __slots__ = ("kids", "pas", "end")

    def __init__(self):
        self.kids = {}
        self.pas = 0
        self.end = 0


class Trie:
    def __init__(self):
        self.root = _Node()

    def insert(self, word: str) -> None:
        node = self.root
        node.pas += 1
        for ch in word:
            node = node.kids.setdefault(ch, _Node())
            node.pas += 1
        node.end += 1

    def _walk(self, s):
        node = self.root
        for ch in s:
            node = node.kids.get(ch)
            if node is None:
                return None
        return node

    def countWordsEqualTo(self, word: str) -> int:
        node = self._walk(word)
        return node.end if node else 0

    def countWordsStartingWith(self, prefix: str) -> int:
        node = self._walk(prefix)
        return node.pas if node else 0

    def erase(self, word: str) -> None:
        node = self.root
        node.pas -= 1
        for ch in word:
            node = node.kids[ch]
            node.pas -= 1
        node.end -= 1
```

## Interview choice
Approach 1 [Likely].
