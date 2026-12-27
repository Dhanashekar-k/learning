# 986. Interval List Intersections: solutions

[LeetCode 986](https://leetcode.com/problems/interval-list-intersections/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Intersect every pair, keep non-empty results, sort.

**Complexity.** Time O(m·n + r log r), space O(r) [Certain].

```python
class Solution:
    def intervalIntersection(self, firstList: List[List[int]], secondList: List[List[int]]) -> List[List[int]]:
        out = []
        for a, b in firstList:
            for c, d in secondList:
                lo, hi = max(a, c), min(b, d)
                if lo <= hi:
                    out.append([lo, hi])
        return sorted(out)
```

## Approach 1: Two pointers, advance the earlier end
**Idea.** Intersect the current pair; drop whichever interval ends first. Two pointers are taught on Day 4, intervals on Day 13.

**Why it works.** Suppose `first[i]` ends no later than `second[j]`. Every later interval of the second list starts after `second[j]` ends, hence after `first[i]` ends, so `first[i]` has no further intersections and can be dropped. Each step drops one interval; intersections are produced in increasing order because both lists are sorted and disjoint [Certain].

**Complexity.** Time O(m + n), space O(r) for the output [Certain].

```python
class Solution:
    def intervalIntersection(self, firstList: List[List[int]], secondList: List[List[int]]) -> List[List[int]]:
        i = j = 0
        out = []
        while i < len(firstList) and j < len(secondList):
            lo = max(firstList[i][0], secondList[j][0])
            hi = min(firstList[i][1], secondList[j][1])
            if lo <= hi:
                out.append([lo, hi])
            if firstList[i][1] < secondList[j][1]:
                i += 1
            else:
                j += 1
        return out
```

## Approach 2: Sweep the endpoints and report depth two
**Idea.** Turn every interval into a start and an end event; sweep in order (starts before ends at equal coordinates, because intervals are closed). An intersection begins when the depth rises to 2 and ends when it falls from 2. Sweeps are taught on Day 13.

**Why it works.** Within one list intervals are disjoint, so depth 2 means one interval from each list covers the point. Processing starts before ends at a shared coordinate keeps single-point intersections [Certain].

**Complexity.** Time O((m + n) log(m + n)), space O(m + n) [Certain]. It generalises to "points covered by at least k of several lists".

```python
class Solution:
    def intervalIntersection(self, firstList: List[List[int]], secondList: List[List[int]]) -> List[List[int]]:
        events = []
        for s, e in firstList + secondList:
            events.append((s, 0))
            events.append((e, 1))
        events.sort()
        out, depth, start = [], 0, 0
        for x, kind in events:
            if kind == 0:
                depth += 1
                if depth == 2:
                    start = x
            else:
                if depth == 2:
                    out.append([start, x])
                depth -= 1
        return out
```

## Interview choice
Approach 1 [Likely]. The whole argument is the one sentence about which pointer to advance.
