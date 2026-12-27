# 252. Meeting Rooms: solutions

[LeetCode 252](https://leetcode.com/problems/meeting-rooms/) (Premium) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The signature below takes a list of `[start, end]` pairs, as the current problem page does [Likely]; older versions used an `Interval` class.

## Brute force
**Idea.** Test every pair of meetings for overlap.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def canAttendMeetings(self, intervals: List[List[int]]) -> bool:
        for i in range(len(intervals)):
            for j in range(i + 1, len(intervals)):
                a, b = intervals[i], intervals[j]
                if a[0] < b[1] and b[0] < a[1]:
                    return False
        return True
```

## Approach 1: Sort by start, check neighbours
**Idea.** After sorting, compare each meeting with the previous one. Taught on Day 13.

**Why it works.** A neighbour conflict is a conflict. Conversely, if every neighbour pair satisfies `start[i + 1] ≥ end[i]`, then `end[i] ≤ start[i + 1] < end[i + 1]`, so for any i < j, `end[i] ≤ start[i + 1] ≤ … ≤ start[j]`: meeting i ends before meeting j starts, and no pair overlaps [Certain].

**Complexity.** Time O(n log n), space O(n) for the sort [Certain].

```python
class Solution:
    def canAttendMeetings(self, intervals: List[List[int]]) -> bool:
        iv = sorted(intervals)
        return all(iv[i][0] >= iv[i - 1][1] for i in range(1, len(iv)))
```

## Approach 2: Sorted starts and ends
**Idea.** Sort the starts and the ends separately; no overlap means the k-th meeting (by start) begins no earlier than the (k−1)-th end.

**Why it works.** With no overlaps, the meetings sorted by start are also sorted by end, so the two sorted lists pair up meeting by meeting. Conversely, if `starts[k] < ends[k − 1]` then at time `starts[k]` at least k meetings have started and at most k − 2 have ended (the (k−1)-th end is later), so two are in progress [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain]. It is the half-step towards Meeting Rooms II.

```python
class Solution:
    def canAttendMeetings(self, intervals: List[List[int]]) -> bool:
        starts = sorted(s for s, _ in intervals)
        ends = sorted(e for _, e in intervals)
        return all(starts[k] >= ends[k - 1] for k in range(1, len(starts)))
```

## Interview choice
Approach 1 [Likely]; it is two lines once sorted. State the half-open convention before coding.
