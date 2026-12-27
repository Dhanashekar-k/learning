# Longest Word with All Prefixes: solutions

[Longest Valid Word with All Prefixes (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/longest-valid-word-with-all-prefixes/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Check every prefix by list membership.

**Complexity.** Time O(n² · L²), space O(1) [Certain].

```python
class Solution:
    def longestValidWord(self, words: List[str]) -> str:
        best = ""
        for w in words:
            if all(w[:i] in words for i in range(1, len(w))):
                if len(w) > len(best) or (len(w) == len(best) and w < best):
                    best = w
        return best
```

## Approach 1: Sort by length with a set of valid words
**Idea.** Validity via the one-shorter prefix. Sorting and hashing are taught on Days 13 and 3.

**Why it works.** By induction on length, w is valid exactly when w[:−1] is valid; sorted order processes w[:−1] before w, and the first valid word of each new longest length is the smallest [Certain].

**Complexity.** Time O(total length · log n), space O(total length) [Certain].

```python
class Solution:
    def longestValidWord(self, words: List[str]) -> str:
        good = {""}
        best = ""
        for w in sorted(set(words), key=lambda s: (len(s), s)):
            if w[:-1] in good:
                good.add(w)
                if len(w) > len(best):
                    best = w
        return best
```

## Approach 2: Trie walk through end-marked nodes
**Idea.** Insert all words; descend only into children that end a word. Tries are taught on Day 26.

**Why it works.** A node is reachable through end-marked nodes exactly when every prefix of its word is in the list; comparing by (length, text) at each reached word picks the answer [Certain].

**Complexity.** Time O(total length), space O(total length) [Certain].

```python
class Solution:
    def longestValidWord(self, words: List[str]) -> str:
        root = {}
        for w in words:
            node = root
            for ch in w:
                node = node.setdefault(ch, {})
            node["$"] = w
        best = ""
        stack = [root]
        while stack:
            node = stack.pop()
            for ch, child in node.items():
                if ch != "$" and "$" in child:
                    w = child["$"]
                    if len(w) > len(best) or (len(w) == len(best) and w < best):
                        best = w
                    stack.append(child)
        return best
```

## Interview choice
Approach 1 in a coding round, Approach 2 if the interviewer wants a trie [Likely].
