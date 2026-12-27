# 648. Replace Words: solutions

[LeetCode 648](https://leetcode.com/problems/replace-words/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every root against every word; keep the shortest match.

**Complexity.** Time O(words · D · L), space O(output) [Certain].

```python
class Solution:
    def replaceWords(self, dictionary: List[str], sentence: str) -> str:
        out = []
        for w in sentence.split():
            best = w
            for r in dictionary:
                if w.startswith(r) and len(r) < len(best):
                    best = r
            out.append(best)
        return " ".join(out)
```

## Approach 1: Trie walk per word
**Idea.** Walk each word down a trie of roots and stop at the first root end. Taught on Day 26.

**Why it works.** The node after i letters stands for the word's first i letters; the first root end met is the shortest root that is a prefix, and falling off the trie proves no root continues [Certain].

**Complexity.** Time O(total root length + total sentence length), space O(total root length) [Certain].

```python
class Solution:
    def replaceWords(self, dictionary: List[str], sentence: str) -> str:
        root = {}
        for r in dictionary:
            node = root
            for ch in r:
                node = node.setdefault(ch, {})
            node["$"] = True
        out = []
        for w in sentence.split():
            node, rep = root, w
            for i, ch in enumerate(w):
                if ch not in node:
                    break
                node = node[ch]
                if "$" in node:
                    rep = w[:i + 1]
                    break
            out.append(rep)
        return " ".join(out)
```

## Approach 2: Set of roots, test prefixes by increasing length
**Idea.** Put the roots in a set; for each word, try its prefixes of length 1, 2, … up to the longest root and stop at the first one in the set. Hashing is taught on Day 3.

**Why it works.** Trying lengths in increasing order finds the shortest matching root first [Certain].

**Complexity.** Time O(Σ min(len, M)^2) over words, M = longest root (each slice is copied and hashed), space O(total root length) [Certain]. Fast in practice because slicing runs in C [Likely].

```python
class Solution:
    def replaceWords(self, dictionary: List[str], sentence: str) -> str:
        roots = set(dictionary)
        M = max(map(len, roots))
        out = []
        for w in sentence.split():
            rep = w
            for k in range(1, min(len(w), M) + 1):
                if w[:k] in roots:
                    rep = w[:k]
                    break
            out.append(rep)
        return " ".join(out)
```

## Interview choice
Approach 1 [Likely]: it is the intended trie problem. Approach 2 is a fine quick answer if you state its quadratic per-word cost.
