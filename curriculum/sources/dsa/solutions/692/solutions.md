# 692. Top K Frequent Words: solutions

[LeetCode 692](https://leetcode.com/problems/top-k-frequent-words/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Count each distinct word with `list.count`, sort by (−count, word).

**Complexity.** Time O(n^2 + n log n), space O(n) [Certain].

```python
class Solution:
    def topKFrequent(self, words: List[str], k: int) -> List[str]:
        distinct = set(words)
        return sorted(distinct, key=lambda w: (-words.count(w), w))[:k]
```

## Approach 1: Count, then sort with a composite key
**Idea.** Counter, then sort distinct words by (−count, word). Counting is taught on Day 3.

**Why it works.** Tuples compare element by element: higher counts first, then alphabetical for ties [Certain].

**Complexity.** Time O(n + d log d) for d distinct words, space O(d) [Certain].

```python
from collections import Counter

class Solution:
    def topKFrequent(self, words: List[str], k: int) -> List[str]:
        cnt = Counter(words)
        return sorted(cnt, key=lambda w: (-cnt[w], w))[:k]
```

## Approach 2: Heap selection of the k best keys
**Idea.** `heapq.nsmallest(k, ...)` with key (−count, word) keeps a bounded heap of size k internally. Heaps are taught on Day 18.

**Why it works.** The k smallest keys are the k best words, and `nsmallest` returns them in ascending key order, which is the required output order [Certain].

**Complexity.** Time O(n + d log k), space O(d) for the counts plus O(k) [Certain]. This meets the follow-up.

```python
import heapq
from collections import Counter

class Solution:
    def topKFrequent(self, words: List[str], k: int) -> List[str]:
        cnt = Counter(words)
        return heapq.nsmallest(k, cnt, key=lambda w: (-cnt[w], w))
```

## Approach 3: Buckets by frequency
**Idea.** Put each distinct word in the bucket of its count; walk buckets from the highest count down, sorting each bucket alphabetically, until k words are taken.

**Why it works.** Buckets visit counts in descending order and sorting within a bucket applies the tie-break [Certain].

**Complexity.** Time O(n + Σ b log b) over bucket sizes b, at most O(n + d log d); space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def topKFrequent(self, words: List[str], k: int) -> List[str]:
        cnt = Counter(words)
        buckets = [[] for _ in range(len(words) + 1)]
        for w, c in cnt.items():
            buckets[c].append(w)
        out = []
        for c in range(len(words), 0, -1):
            for w in sorted(buckets[c]):
                out.append(w)
                if len(out) == k:
                    return out
        return out
```

## Interview choice
Approach 1 [Likely] first, then Approach 2 for the follow-up. If you hand-roll a size-k min-heap instead, the eviction order must invert the tie-break (evict the alphabetically larger word first), which is the usual bug.
