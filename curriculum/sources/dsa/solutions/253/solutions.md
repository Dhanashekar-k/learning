# 253. Meeting Rooms II: solutions

[LeetCode 253](https://leetcode.com/problems/meeting-rooms-ii/) (Premium) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Why rooms = maximum overlap: meetings in progress at the same moment need distinct rooms; and assigning meetings by start time to any free room never needs more rooms than the overlap at that start [Certain]. This is the half-open version of Divide Intervals Into Minimum Number of Groups (2406).

## Brute force
**Idea.** For each start time, count meetings in progress.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        return max(sum(1 for s2, e2 in intervals if s2 <= s < e2) for s, _ in intervals)
```

## Approach 1: Sorted starts and ends with two pointers
**Idea.** Walk starts in order; free every room whose end is at or before the current start. Taught on Days 4 and 13.

**Why it works.** When processing the (i+1)-th start s, `j` counts ends `≤ s`. Every meeting that ended is among those started (end > start), so `i + 1 − j` is exactly the number of meetings with `start ≤ s < end` [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        starts = sorted(s for s, _ in intervals)
        ends = sorted(e for _, e in intervals)
        j = best = 0
        for i, s in enumerate(starts):
            while ends[j] <= s:
                j += 1
            best = max(best, i + 1 - j)
        return best
```

## Approach 2: Sorted events with ends first
**Idea.** `(end, −1)` and `(start, +1)` events sorted so that at equal times −1 comes first; the maximum running sum is the answer.

**Why it works.** After all events at times ≤ t, the sum counts meetings with `start ≤ t < end`; ending first at equal times implements the half-open rule [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        events = sorted([(s, 1) for s, _ in intervals] + [(e, -1) for _, e in intervals])
        cur = best = 0
        for _, d in events:
            cur += d
            best = max(best, cur)
        return best
```

## Approach 3: Min-heap of end times
**Idea.** Sort by start; keep a min-heap of end times of rooms in use; if the earliest end is `≤` the new start, reuse that room. Heaps are taught on Day 18.

**Why it works.** The heap holds one end time per room. Reusing the room that frees earliest is always possible when any room is free, so the heap grows only when every room is busy, i.e. when the overlap increases [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain]. It also yields a room assignment.

```python
import heapq

class Solution:
    def minMeetingRooms(self, intervals: List[List[int]]) -> int:
        ends = []
        for s, e in sorted(intervals):
            if ends and ends[0] <= s:
                heapq.heapreplace(ends, e)
            else:
                heapq.heappush(ends, e)
        return len(ends)
```

## Interview choice
Approach 3 [Likely]; it is what most interviewers expect and it extends to "which room does each meeting get". Approach 1 is equally fast and needs no heap; mention it as the alternative.
