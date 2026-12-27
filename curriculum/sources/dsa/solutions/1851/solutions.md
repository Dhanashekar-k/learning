# 1851. Minimum Interval to Include Each Query: solutions

[LeetCode 1851](https://leetcode.com/problems/minimum-interval-to-include-each-query/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Scan every interval for every query.

**Complexity.** Time O(n · q), space O(q) [Certain].

```python
class Solution:
    def minInterval(self, intervals: List[List[int]], queries: List[int]) -> List[int]:
        out = []
        for q in queries:
            sizes = [r - l + 1 for l, r in intervals if l <= q <= r]
            out.append(min(sizes) if sizes else -1)
        return out
```

## Approach 1: Offline sweep with a min-heap
**Idea.** Sorted queries; push started intervals, discard expired ones from the top. Heaps are taught on Day 18, sweeps on Day 38.

**Why it works.** Invariant: when query q is answered, the heap contains every interval with l ≤ q, possibly some with r < q. Expired intervals stay expired for larger queries, so popping them from the top is safe, and the first non-expired top is the smallest interval containing q [Certain].

**Complexity.** Time O((n + q) log n + q log q), space O(n + q) [Certain].

```python
import heapq

class Solution:
    def minInterval(self, intervals: List[List[int]], queries: List[int]) -> List[int]:
        intervals = sorted(intervals)
        out = [-1] * len(queries)
        heap, i = [], 0
        for qi in sorted(range(len(queries)), key=queries.__getitem__):
            q = queries[qi]
            while i < len(intervals) and intervals[i][0] <= q:
                l, r = intervals[i]
                heapq.heappush(heap, (r - l + 1, r))
                i += 1
            while heap and heap[0][1] < q:
                heapq.heappop(heap)
            if heap:
                out[qi] = heap[0][0]
        return out
```

## Approach 2: Intervals by size, union-find over sorted queries
**Idea.** Process intervals from smallest to largest; each one answers every still-unanswered query inside it. Unanswered queries (sorted) are skipped with a "next unanswered" union-find. Union-find is taught on Day 25.

**Why it works.** The first interval (by size) that contains a query is its answer; each query is answered once and then linked to its successor, so later intervals jump over it [Certain].

**Complexity.** Time O(n log n + q log q + (n + q) α), space O(q) [Certain].

```python
from bisect import bisect_left

class Solution:
    def minInterval(self, intervals: List[List[int]], queries: List[int]) -> List[int]:
        qs = sorted(set(queries))
        m = len(qs)
        ans = [-1] * m
        nxt = list(range(m + 1))

        def find(x):
            while nxt[x] != x:
                nxt[x] = nxt[nxt[x]]
                x = nxt[x]
            return x

        for l, r in sorted(intervals, key=lambda iv: iv[1] - iv[0]):
            j = find(bisect_left(qs, l))
            while j < m and qs[j] <= r:
                ans[j] = r - l + 1
                nxt[j] = j + 1
                j = find(j + 1)
        where = {v: i for i, v in enumerate(qs)}
        return [ans[where[q]] for q in queries]
```

## Interview choice
Approach 1 [Likely]; the offline sorted-query sweep is the pattern to name.
