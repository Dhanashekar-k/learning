# 2402. Meeting Rooms III: solutions

[LeetCode 2402](https://leetcode.com/problems/meeting-rooms-iii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Scan the rooms for every meeting.

**Complexity.** Time O(m log m + m·n), space O(n) [Certain].

```python
class Solution:
    def mostBooked(self, n: int, meetings: List[List[int]]) -> int:
        end = [0] * n
        count = [0] * n
        for s, e in sorted(meetings):
            free = [r for r in range(n) if end[r] <= s]
            if free:
                r = free[0]
                end[r] = e
            else:
                r = min(range(n), key=lambda x: (end[x], x))
                end[r] += e - s
            count[r] += 1
        return count.index(max(count))
```

## Approach 1: Free-room heap and busy-room heap
**Idea.** Free rooms by number, busy rooms by (end, number). Heaps are taught on Day 18, sweeps on Day 38.

**Why it works.** Invariant: before a meeting starting at s, free holds exactly the rooms whose last meeting ended by s, and busy the others with their end times. The rules pick the smallest free room, or else the room minimising (end, number); each heap's top is exactly that choice [Certain].

**Complexity.** Time O(m log m + m log n), space O(n) [Certain].

```python
import heapq

class Solution:
    def mostBooked(self, n: int, meetings: List[List[int]]) -> int:
        free = list(range(n))
        busy = []
        count = [0] * n
        for s, e in sorted(meetings):
            while busy and busy[0][0] <= s:
                heapq.heappush(free, heapq.heappop(busy)[1])
            if free:
                r = heapq.heappop(free)
                heapq.heappush(busy, (e, r))
            else:
                t, r = heapq.heappop(busy)
                heapq.heappush(busy, (t + e - s, r))
            count[r] += 1
        return count.index(max(count))
```

## Interview choice
Approach 1 [Likely]; explain why one heap is not enough.
