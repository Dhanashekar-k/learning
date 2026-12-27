# 2187. Minimum Time to Complete Trips: solutions

[LeetCode 2187](https://leetcode.com/problems/minimum-time-to-complete-trips/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every time from 1 upwards.

**Complexity.** Time O(answer · n), space O(1) [Certain].

```python
class Solution:
    def minimumTime(self, time: List[int], totalTrips: int) -> int:
        t = 1
        while sum(t // x for x in time) < totalTrips:
            t += 1
        return t
```

## Approach 1: Binary search on the time
**Idea.** Find the first time whose trip count reaches the target. Taught on Day 11.

**Why it works.** `trips(t) = sum(t // x)` is non-decreasing in t, so "enough trips" is false then true; `min(time) · totalTrips` is enough because the fastest bus alone completes the trips by then. The boundary invariant gives the first time that is enough [Certain].

**Complexity.** Time O(n log(min(time) · totalTrips)), about 47 iterations; space O(1) [Certain].

```python
class Solution:
    def minimumTime(self, time: List[int], totalTrips: int) -> int:
        lo, hi = 1, min(time) * totalTrips
        while lo < hi:
            mid = (lo + hi) // 2
            done = 0
            for x in time:
                done += mid // x
                if done >= totalTrips:
                    break
            if done >= totalTrips:
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Why not simulate with a min-heap
A natural first idea is to pop, totalTrips times, the bus whose next trip finishes earliest (heaps are taught on Day 18). It is correct, because completions come out in time order, but it costs O(totalTrips · log n) time and O(n) space, about 2·10^8 heap operations at totalTrips = 10^7, far too slow [Certain]. It is shown here (compiled, not timed) to explain why the answer-space search wins.

```python
import heapq

def minimum_time_by_simulation(time, totalTrips):
    heap = [(x, x) for x in time]
    heapq.heapify(heap)
    t = 0
    for _ in range(totalTrips):
        t, x = heapq.heappop(heap)
        heapq.heappush(heap, (t + x, x))
    return t
```

## Interview choice
Approach 1 [Likely]. Mention the heap simulation as the natural first idea and why its cost grows with totalTrips, which can be 10^7.
