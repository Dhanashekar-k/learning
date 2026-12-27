# 731. My Calendar II: solutions

[LeetCode 731](https://leetcode.com/problems/my-calendar-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Coverage is constant between event starts, so testing the starts inside [s, e) (plus s) finds any point covered three times.

**Complexity.** Time O(n^2) per call, space O(n) [Certain].

```python
class MyCalendarTwo:
    def __init__(self):
        self.events = []

    def book(self, startTime: int, endTime: int) -> bool:
        points = {startTime} | {a for a, _ in self.events if startTime <= a < endTime}
        for x in points:
            if sum(1 for a, b in self.events if a <= x < b) >= 2:
                return False
        self.events.append((startTime, endTime))
        return True
```

## Approach 1: Single and double lists
**Idea.** Keep accepted events and their pairwise overlaps. Interval reasoning is taught on Day 13, sweeps on Day 38.

**Why it works.** Invariant: the union of the regions in double is exactly the set of points covered twice, and no point is covered three times. A new event creates a triple exactly where it meets that union. If accepted, the newly double-covered points are its intersections with single events, which are appended [Certain].

**Complexity.** Time O(n) per call, space O(n^2) worst case for double (O(n) in practice) [Certain].

```python
class MyCalendarTwo:
    def __init__(self):
        self.single = []
        self.double = []

    def book(self, startTime: int, endTime: int) -> bool:
        for a, b in self.double:
            if startTime < b and a < endTime:
                return False
        for a, b in self.single:
            if startTime < b and a < endTime:
                self.double.append((max(a, startTime), min(b, endTime)))
        self.single.append((startTime, endTime))
        return True
```

## Approach 2: Difference counts and a sweep
**Idea.** Add +1 at start and −1 at end in a map, sweep the sorted keys, and undo if the running count reaches 3. Difference arrays are taught on Day 6.

**Why it works.** The running prefix sum at a key is the coverage just after that key, and coverage only changes at keys [Certain].

**Complexity.** Time O(n log n) per call, space O(n) [Certain].

```python
from collections import defaultdict

class MyCalendarTwo:
    def __init__(self):
        self.delta = defaultdict(int)

    def book(self, startTime: int, endTime: int) -> bool:
        self.delta[startTime] += 1
        self.delta[endTime] -= 1
        cur = 0
        for x in sorted(self.delta):
            cur += self.delta[x]
            if cur >= 3:
                self.delta[startTime] -= 1
                self.delta[endTime] += 1
                return False
        return True
```

## Interview choice
Approach 1 [Likely]; Approach 2 generalises to My Calendar III (k-booking).
