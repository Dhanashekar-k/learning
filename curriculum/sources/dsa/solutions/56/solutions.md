# 56. Merge Intervals: solutions

[LeetCode 56](https://leetcode.com/problems/merge-intervals/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Keep merging any overlapping pair until none is left.

**Complexity.** Time O(n^3) worst case, space O(n) [Certain].

```python
class Solution:
    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        iv = [list(x) for x in intervals]
        changed = True
        while changed:
            changed = False
            for i in range(len(iv)):
                for j in range(i + 1, len(iv)):
                    a, b = iv[i], iv[j]
                    if a[0] <= b[1] and b[0] <= a[1]:
                        iv[i] = [min(a[0], b[0]), max(a[1], b[1])]
                        del iv[j]
                        changed = True
                        break
                if changed:
                    break
        return iv
```

## Approach 1: Sort by start, sweep
**Idea.** After sorting, extend the last merged interval or start a new one. Taught on Day 13.

**Why it works.** Invariant: the output is the union of the intervals processed so far, as disjoint intervals in order, and every processed interval ends at or before the last output end. A new interval starts at or after every earlier start, so it can only overlap the last output interval; if it starts after that interval's end, no later interval can reach back either, so the last interval is final [Certain].

**Complexity.** Time O(n log n), space O(n) for the output and the sort [Certain].

```python
class Solution:
    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        out = []
        for s, e in sorted(intervals, key=lambda x: x[0]):
            if out and s <= out[-1][1]:
                out[-1][1] = max(out[-1][1], e)
            else:
                out.append([s, e])
        return out
```

## Approach 2: Coverage sweep over doubled coordinates
**Idea.** Coordinates are at most 10^4, so mark each interval as +1 at `2·start` and −1 after `2·end` in a difference array (doubling makes a zero-length interval cover one slot and keeps `[1, 2]` and `[3, 4]` apart); runs of positive coverage are the merged intervals. Difference arrays are taught on Day 6.

**Why it works.** A doubled point is covered exactly when some interval contains it; touching intervals share the doubled endpoint, so their coverage is contiguous, while integer intervals with a gap leave an odd slot uncovered [Certain].

**Complexity.** Time O(n + C) with C = 2·10^4, space O(C) [Certain]. No sort; it depends on the small coordinate range.

```python
class Solution:
    def merge(self, intervals: List[List[int]]) -> List[List[int]]:
        C = 2 * 10 ** 4 + 2
        diff = [0] * (C + 1)
        for s, e in intervals:
            diff[2 * s] += 1
            diff[2 * e + 1] -= 1
        out, cover, start = [], 0, None
        for x in range(C + 1):
            cover += diff[x]
            if cover > 0 and start is None:
                start = x
            elif cover == 0 and start is not None:
                out.append([start // 2, (x - 1) // 2])
                start = None
        return out
```

## Interview choice
Approach 1 [Likely]: the standard pattern for every interval problem: sort by start, keep the last interval open. Say why touching intervals merge (`<=`).
