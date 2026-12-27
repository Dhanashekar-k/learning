# 732. My Calendar III: solutions

[LeetCode 732](https://leetcode.com/problems/my-calendar-iii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Full event sweep per call.

**Complexity.** Time O(n log n) per call, space O(n) [Certain].

```python
class MyCalendarThree:
    def __init__(self):
        self.ev = []

    def book(self, startTime: int, endTime: int) -> int:
        self.ev.append((startTime, 1))
        self.ev.append((endTime, -1))
        cur = best = 0
        for _, d in sorted(self.ev):
            cur += d
            best = max(best, cur)
        return best
```

## Approach 1: Sorted boundary map
**Idea.** Deltas at sorted boundaries, swept per call. Sweep lines are taught on Day 38.

**Why it works.** The active count on [t_k, t_{k+1}) is the prefix sum of deltas up to t_k, and every overlap maximum occurs on one of these segments [Certain].

**Complexity.** Time O(n) per call, space O(n) [Certain].

```python
from bisect import insort

class MyCalendarThree:
    def __init__(self):
        self.keys, self.delta = [], {}

    def book(self, startTime: int, endTime: int) -> int:
        for t, d in ((startTime, 1), (endTime, -1)):
            if t not in self.delta:
                insort(self.keys, t)
                self.delta[t] = 0
            self.delta[t] += d
        cur = best = 0
        for t in self.keys:
            cur += self.delta[t]
            if cur > best:
                best = cur
        return best
```

## Approach 2: Dynamic segment tree with range add and max
**Idea.** Add 1 on [start, end), read the global max. Segment trees are taught on Day 41.

**Why it works.** Each node stores lazy (adds covering it entirely) and mx = lazy + max(children), so the root's mx is the maximum count over all times; untouched children are implicitly 0 [Certain].

**Complexity.** Time O(log C) per call, space O(n log C) [Certain].

```python
class MyCalendarThree:
    def __init__(self):
        self.mx = {}
        self.lz = {}

    def _add(self, node, lo, hi, l, r):
        if r <= lo or hi <= l:
            return
        if l <= lo and hi <= r:
            self.mx[node] = self.mx.get(node, 0) + 1
            self.lz[node] = self.lz.get(node, 0) + 1
            return
        mid = (lo + hi) // 2
        self._add(2 * node, lo, mid, l, r)
        self._add(2 * node + 1, mid, hi, l, r)
        self.mx[node] = self.lz.get(node, 0) + max(self.mx.get(2 * node, 0), self.mx.get(2 * node + 1, 0))

    def book(self, startTime: int, endTime: int) -> int:
        self._add(1, 0, 10 ** 9, startTime, endTime)
        return self.mx.get(1, 0)
```

## Interview choice
Approach 1 at 400 calls; Approach 2 if calls grow [Likely].
