# Word ladder II: solutions

[Word Ladder II (LeetCode 126, Striver A2Z item)](https://leetcode.com/problems/word-ladder-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Paths may come in any order; the checker sorts them.

## Brute force
**Idea.** DFS over simple paths, keeping the shortest.

**Complexity.** Time exponential, space O(W) [Certain].

```python
class Solution:
    def findLadders(self, beginWord: str, endWord: str, wordList: List[str]) -> List[List[str]]:
        words = list(dict.fromkeys(wordList))

        def adj(a, b):
            return sum(x != y for x, y in zip(a, b)) == 1

        best, out, path = [float("inf")], [], [beginWord]

        def go(w):
            if len(path) > best[0]:
                return
            if w == endWord:
                if len(path) < best[0]:
                    best[0] = len(path)
                    out.clear()
                out.append(path[:])
                return
            for x in words:
                if x not in path and adj(w, x):
                    path.append(x)
                    go(x)
                    path.pop()

        go(beginWord)
        return out
```

## Approach 1: BFS layers with parents, then backtracking
**Idea.** Distances first, paths second. BFS shortest paths are taught on Day 23, backtracking on Day 19.

**Why it works.** A path is shortest exactly when each step moves from layer d to layer d + 1; parents[] stores all and only those edges, so backtracking from endWord enumerates exactly the shortest paths [Certain].

**Complexity.** Time O(W · L · 26) plus the output size, space O(W · L) plus the output [Likely].

```python
from collections import defaultdict

class Solution:
    def findLadders(self, beginWord: str, endWord: str, wordList: List[str]) -> List[List[str]]:
        words = set(wordList)
        if endWord not in words:
            return []
        parents = defaultdict(list)
        layer = {beginWord}
        words.discard(beginWord)
        found = False
        while layer and not found:
            nxt = defaultdict(list)
            for w in layer:
                for i in range(len(w)):
                    for ch in "abcdefghijklmnopqrstuvwxyz":
                        if ch != w[i]:
                            cand = w[:i] + ch + w[i + 1:]
                            if cand in words:
                                nxt[cand].append(w)
            words -= nxt.keys()
            for k, ps in nxt.items():
                parents[k].extend(ps)
            found = endWord in nxt
            layer = set(nxt)
        if not found:
            return []
        out, path = [], [endWord]

        def back(w):
            if w == beginWord:
                out.append(path[::-1])
                return
            for p in parents[w]:
                path.append(p)
                back(p)
                path.pop()

        back(endWord)
        return out
```

## Interview choice
Approach 1 [Likely]; say up front that the output can be exponential.
