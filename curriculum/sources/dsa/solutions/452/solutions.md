# 452. Minimum Number of Arrows to Burst Balloons: solutions

[LeetCode 452](https://leetcode.com/problems/minimum-number-of-arrows-to-burst-balloons/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Some optimal answer uses only balloon end points as arrow positions; try sets of them in increasing size.

**Complexity.** Time exponential (all subsets of end points in the worst case), space O(n) [Certain].

```python
from itertools import combinations

class Solution:
    def findMinArrowShots(self, points: List[List[int]]) -> int:
        ends = sorted({e for _, e in points})
        for k in range(1, len(points) + 1):
            for arrows in combinations(ends, k):
                if all(any(s <= x <= e for x in arrows) for s, e in points):
                    return k
        return len(points)
```

## Approach 1: Greedy by earliest end
**Idea.** Sort by end; shoot at the end of the first unburst balloon and skip all balloons it hits. Taught on Day 13.

**Why it works.** The earliest-ending unburst balloon must be hit by an arrow at or before its end; moving that arrow to exactly its end only adds balloons (every unburst balloon ends no earlier, so it is hit if it starts by then). Induction on the remaining balloons gives an optimal count [Certain].

**Complexity.** Time O(n log n), space O(n) for the sort [Certain].

```python
class Solution:
    def findMinArrowShots(self, points: List[List[int]]) -> int:
        arrows, pos = 0, float("-inf")
        for s, e in sorted(points, key=lambda p: p[1]):
            if s > pos:
                arrows += 1
                pos = e
        return arrows
```

## Approach 2: Sort by start, shrink the shared window
**Idea.** Sort by start; keep the intersection end of the current group (the smallest end so far); a balloon starting after it needs a new arrow.

**Why it works.** A group can share one arrow exactly when all its intervals intersect, i.e. every start is at most the smallest end in the group; starting a new group as soon as that fails uses the fewest groups, by the same forced-arrow argument [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def findMinArrowShots(self, points: List[List[int]]) -> int:
        pts = sorted(points)
        arrows = 1
        end = pts[0][1]
        for s, e in pts[1:]:
            if s > end:
                arrows += 1
                end = e
            else:
                end = min(end, e)
        return arrows
```

## Interview choice
Approach 1 [Likely]. It is the same greedy as Non-overlapping Intervals with the comparison flipped for "touching counts": the answer equals the maximum number of pairwise non-touching balloons.
