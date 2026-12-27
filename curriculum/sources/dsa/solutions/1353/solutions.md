# 1353. Maximum Number of Events That Can Be Attended: solutions

[LeetCode 1353](https://leetcode.com/problems/maximum-number-of-events-that-can-be-attended/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each event, skip it or put it on a free day in its range; keep the best count.

**Complexity.** Time exponential, space O(n + D) [Certain].

```python
class Solution:
    def maxEvents(self, events: List[List[int]]) -> int:
        used = set()
        best = 0

        def go(i, cnt):
            nonlocal best
            if cnt + len(events) - i <= best:
                return
            if i == len(events):
                best = cnt
                return
            s, e = events[i]
            for d in range(s, e + 1):
                if d not in used:
                    used.add(d)
                    go(i + 1, cnt + 1)
                    used.discard(d)
            go(i + 1, cnt)

        go(0, 0)
        return best
```

## Approach 1: Day sweep with a min-heap of end days
**Idea.** Each day, attend the available event that ends soonest. Greedy is taught on Day 32, heap sweeps on Day 38.

**Why it works.** Exchange argument: take an optimal schedule that agrees with the greedy before day d, and let g be the available event with the smallest end. If the schedule leaves d empty, move g to d (from its later day, or add it if unattended). If it attends some other event f on d: when g is attended later on day d', swap them (f is available on d, so f's end ≥ g's end ≥ d' and f fits on d'); when g is unattended, replace f by g. In every case the count does not drop and the schedule now agrees with the greedy on day d as well [Certain].

**Complexity.** Time O((n + D) log n), space O(n) [Certain].

```python
import heapq

class Solution:
    def maxEvents(self, events: List[List[int]]) -> int:
        events.sort()
        heap, i, n, ans = [], 0, len(events), 0
        day = events[0][0]
        while i < n or heap:
            if not heap and i < n and events[i][0] > day:
                day = events[i][0]
            while i < n and events[i][0] == day:
                heapq.heappush(heap, events[i][1])
                i += 1
            while heap and heap[0] < day:
                heapq.heappop(heap)
            if heap:
                heapq.heappop(heap)
                ans += 1
            day += 1
        return ans
```

## Interview choice
Approach 1 [Likely]; explain the exchange argument in two sentences.
