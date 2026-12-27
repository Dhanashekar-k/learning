# 127. Word Ladder: solutions

[LeetCode 127](https://leetcode.com/problems/word-ladder/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** BFS; neighbours by comparing with every list word.

**Complexity.** Time O(N^2·L), space O(N) [Certain].

```python
from collections import deque

class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        if endWord not in wordList:
            return 0
        seen, q = {beginWord}, deque([(beginWord, 1)])
        while q:
            w, d = q.popleft()
            if w == endWord:
                return d
            for v in wordList:
                if v not in seen and sum(a != b for a, b in zip(w, v)) == 1:
                    seen.add(v)
                    q.append((v, d + 1))
        return 0
```

## Approach 1: BFS with wildcard buckets
**Idea.** Group words by one-letter wildcard patterns; BFS through the buckets. Taught on Days 3 and 23.

**Why it works.** Two words are neighbours exactly when they share a pattern, so the buckets list all neighbours; BFS gives the shortest ladder. Clearing a bucket after use is safe because every word in it has been enqueued at this level or earlier [Certain].

**Complexity.** Time O(N·L^2), space O(N·L^2) for the patterns [Certain].

```python
from collections import defaultdict, deque

class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        words = set(wordList)
        if endWord not in words:
            return 0
        buckets = defaultdict(list)
        for w in words:
            for i in range(len(w)):
                buckets[w[:i] + "*" + w[i + 1:]].append(w)
        seen, q = {beginWord}, deque([(beginWord, 1)])
        while q:
            w, d = q.popleft()
            for i in range(len(w)):
                key = w[:i] + "*" + w[i + 1:]
                for v in buckets.pop(key, []):
                    if v == endWord:
                        return d + 1
                    if v not in seen:
                        seen.add(v)
                        q.append((v, d + 1))
        return 0
```

## Approach 2: Bidirectional BFS generating neighbours letter by letter
**Idea.** Expand the smaller of two frontiers (from begin and from end), generating neighbours by trying each letter at each position and keeping those in the remaining word set.

**Why it works.** The neighbour relation is symmetric, so meeting in the middle finds a shortest ladder; removing words from the set as they are reached prevents revisits [Certain].

**Complexity.** Time O(N·26·L^2) worst case, usually far less work than one-sided BFS; space O(N) [Certain].

```python
from string import ascii_lowercase

class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: List[str]) -> int:
        words = set(wordList)
        if endWord not in words:
            return 0
        front, back, steps = {beginWord}, {endWord}, 1
        words.discard(beginWord)
        words.discard(endWord)
        while front and back:
            if len(front) > len(back):
                front, back = back, front
            steps += 1
            nxt = set()
            for w in front:
                for i in range(len(w)):
                    for ch in ascii_lowercase:
                        v = w[:i] + ch + w[i + 1:]
                        if v in back:
                            return steps
                        if v in words:
                            words.discard(v)
                            nxt.add(v)
            front = nxt
        return 0
```

## Interview choice
Approach 1 [Likely]; mention bidirectional BFS as the optimisation when asked.
