# 981. Time Based Key-Value Store: solutions

[LeetCode 981](https://leetcode.com/problems/time-based-key-value-store/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Store each key's history; scan it on `get`.

**Complexity.** Time O(1) per `set`, O(k) per `get`; space O(total) [Certain].

```python
class TimeMap:
    def __init__(self):
        self.h = {}

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.h.setdefault(key, []).append((timestamp, value))

    def get(self, key: str, timestamp: int) -> str:
        best = ""
        for t, v in self.h.get(key, []):
            if t <= timestamp:
                best = v
        return best
```

## Approach 1: Per-key sorted lists with bisect
**Idea.** Keep each key's timestamps and values in parallel lists (sorted because timestamps increase) and binary-search the query. Taught on Days 10 and 11.

**Why it works.** Invariant: `times[key]` is sorted ascending and `vals[key][i]` was set at `times[key][i]`. `bisect_right(times, t)` is the first index with timestamp > t, so one less is the last timestamp ≤ t [Certain].

**Complexity.** Time O(1) per `set`, O(log k) per `get`; space O(total) [Certain].

```python
from bisect import bisect_right

class TimeMap:
    def __init__(self):
        self.times = {}
        self.vals = {}

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.times.setdefault(key, []).append(timestamp)
        self.vals.setdefault(key, []).append(value)

    def get(self, key: str, timestamp: int) -> str:
        ts = self.times.get(key)
        if not ts:
            return ""
        i = bisect_right(ts, timestamp) - 1
        return self.vals[key][i] if i >= 0 else ""
```

## Approach 2: Hand-written boundary search on (timestamp, value) pairs
**Idea.** One list of pairs per key and an explicit search for the last pair with timestamp ≤ t, as you would write it without `bisect`.

**Why it works.** Invariant: entries before `lo` have timestamp ≤ t and entries from `hi` on have timestamp > t; at the end `lo − 1` is the answer's index [Certain].

**Complexity.** Time O(1) per `set`, O(log k) per `get`; space O(total) [Certain].

```python
class TimeMap:
    def __init__(self):
        self.h = {}

    def set(self, key: str, value: str, timestamp: int) -> None:
        self.h.setdefault(key, []).append((timestamp, value))

    def get(self, key: str, timestamp: int) -> str:
        a = self.h.get(key, [])
        lo, hi = 0, len(a)
        while lo < hi:
            mid = (lo + hi) // 2
            if a[mid][0] <= timestamp:
                lo = mid + 1
            else:
                hi = mid
        return a[lo - 1][1] if lo > 0 else ""
```

## Interview choice
Approach 1 [Likely]. Say why no sorting is needed (timestamps increase) and why it is `bisect_right − 1` (an entry exactly at t counts). If the interviewer drops the increasing-timestamps guarantee, a sorted container (`sortedcontainers.SortedList`, available on LeetCode) replaces the lists.
