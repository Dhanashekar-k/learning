# Sort Characters by Frequency: solutions

[Sort Characters by Frequency (LeetCode 451, Striver A2Z item)](https://leetcode.com/problems/sort-characters-by-frequency/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Ties may appear in any order; the checker validates the frequency order and grouping.

## Brute force
**Idea.** Pick the most frequent remaining character each round.

**Complexity.** Time O(d · n), space O(n) [Certain].

```python
class Solution:
    def frequencySort(self, s: str) -> str:
        out, rest = [], s
        while rest:
            c = max(set(rest), key=lambda ch: (rest.count(ch), ch))
            out.append(c * rest.count(c))
            rest = rest.replace(c, "")
        return "".join(out)
```

## Approach 1: Count, then sort the distinct characters
**Idea.** One Counter and a sort of at most 62 keys. Counting is taught on Day 3.

**Why it works.** Each character appears exactly cnt[c] times in a contiguous block, and blocks are ordered by non-increasing count [Certain].

**Complexity.** Time O(n + d log d), space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def frequencySort(self, s: str) -> str:
        cnt = Counter(s)
        return "".join(c * k for c, k in sorted(cnt.items(), key=lambda p: -p[1]))
```

## Approach 2: Bucket by frequency
**Idea.** Bucket i holds the characters occurring i times; read buckets from n down.

**Why it works.** Buckets are indexed by count, so reading from high to low emits blocks in non-increasing frequency without sorting [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def frequencySort(self, s: str) -> str:
        cnt = Counter(s)
        buckets = [[] for _ in range(len(s) + 1)]
        for c, k in cnt.items():
            buckets[k].append(c)
        out = []
        for k in range(len(s), 0, -1):
            for c in buckets[k]:
                out.append(c * k)
        return "".join(out)
```

## Interview choice
Approach 1 [Likely].
