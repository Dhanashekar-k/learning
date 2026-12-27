# 853. Car Fleet: solutions

[LeetCode 853](https://leetcode.com/problems/car-fleet/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Arrival times are compared exactly with `Fraction` or by cross-multiplying, so a catch-up exactly at the target is never misjudged.

## Brute force
**Idea.** Sort by position (nearest first); a car is a fleet leader exactly when it arrives later than every car ahead of it.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
from fractions import Fraction

class Solution:
    def carFleet(self, target: int, position: List[int], speed: List[int]) -> int:
        cars = sorted(zip(position, speed), reverse=True)
        times = [Fraction(target - p, s) for p, s in cars]
        fleets = 0
        for i, t in enumerate(times):
            if all(t > times[j] for j in range(i)):
                fleets += 1
        return fleets
```

## Approach 1: Sort, then track the fleet ahead
**Idea.** Scan from the car nearest the target; keep the latest arrival time seen; a later time starts a new fleet. Sorting is from Day 2; the scan is the monotonic-stack idea of Day 9 with only the top kept.

**Why it works.** A car is blocked exactly when some car ahead arrives no earlier than it would alone; the slowest such car ahead determines this, and it is the running maximum of arrival times. Each new maximum is a car that nothing ahead blocks, so it leads a fleet; every other car merges into the fleet ahead [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def carFleet(self, target: int, position: List[int], speed: List[int]) -> int:
        fleets = 0
        lead_d, lead_s = 0, 1                       # the fleet ahead's distance and speed (time 0 at first)
        for p, s in sorted(zip(position, speed), reverse=True):
            d = target - p
            if d * lead_s > lead_d * s:             # d / s > lead_d / lead_s: arrives later, new fleet
                fleets += 1
                lead_d, lead_s = d, s
        return fleets
```

## Approach 2: Explicit monotonic stack of fleet times
**Idea.** Push each car's arrival time (nearest car first); if it is not later than the stack's top, pop it again (it merges). The stack's size is the answer. This is the lesson's stack form.

**Why it works.** The stack keeps strictly increasing arrival times from bottom to top: one entry per fleet leader. A car with a time at most the top's catches that fleet and is removed [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from fractions import Fraction

class Solution:
    def carFleet(self, target: int, position: List[int], speed: List[int]) -> int:
        st = []
        for p, s in sorted(zip(position, speed), reverse=True):
            st.append(Fraction(target - p, s))
            if len(st) >= 2 and st[-1] <= st[-2]:
                st.pop()
        return len(st)
```

## Approach 3: Counting sort by position
**Idea.** Positions are distinct integers below target (at most 10^6), so place each car's arrival time in an array indexed by position, then scan from the target downwards. No comparison sort.

**Why it works.** Same running-maximum argument as Approach 1; the array visits cars in descending position order [Certain].

**Complexity.** Time O(n + target), space O(target) [Certain]. Faster than sorting only when target is not much larger than n.

```python
class Solution:
    def carFleet(self, target: int, position: List[int], speed: List[int]) -> int:
        at = [0] * target
        for p, s in zip(position, speed):
            at[p] = s
        fleets = 0
        lead_d, lead_s = 0, 1
        for p in range(target - 1, -1, -1):
            s = at[p]
            if s:
                d = target - p
                if d * lead_s > lead_d * s:
                    fleets += 1
                    lead_d, lead_s = d, s
        return fleets
```

## Interview choice
Approach 1 or 2 [Likely]. The insight to say aloud: after sorting by position, a car only interacts with the slowest fleet ahead of it. Mention exact comparison of times (cross-multiplication) to show you thought about floating point.
