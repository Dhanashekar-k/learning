# 218. The Skyline Problem: solutions

[LeetCode 218](https://leetcode.com/problems/the-skyline-problem/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Height at every edge coordinate by scanning all buildings.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def getSkyline(self, buildings: List[List[int]]) -> List[List[int]]:
        xs = sorted({x for l, r, _ in buildings for x in (l, r)})
        out, prev = [], 0
        for x in xs:
            h = max((hh for l, r, hh in buildings if l <= x < r), default=0)
            if h != prev:
                out.append([x, h])
                prev = h
        return out
```

## Approach 1: Sweep with a lazy-deletion max-heap
**Idea.** Active buildings in a heap keyed by height; discard ended ones when they reach the top. Taught on Day 38.

**Why it works.** The outline height on [x, next x) is the tallest building with left ≤ x < right. After pushing every building with left ≤ x, the heap contains all candidates plus some that have ended; popping ended tops leaves a top that is active, and ended entries below it do not matter until they surface [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
import heapq

class Solution:
    def getSkyline(self, buildings: List[List[int]]) -> List[List[int]]:
        xs = sorted({x for l, r, _ in buildings for x in (l, r)})
        heap, out, i, n = [], [], 0, len(buildings)
        for x in xs:
            while i < n and buildings[i][0] <= x:
                l, r, h = buildings[i]
                heapq.heappush(heap, (-h, r))
                i += 1
            while heap and heap[0][1] <= x:
                heapq.heappop(heap)
            h = -heap[0][0] if heap else 0
            if not out or out[-1][1] != h:
                out.append([x, h])
        return out
```

## Approach 2: Divide and conquer, merging skylines
**Idea.** Compute the skylines of the two halves and merge them like merge sort, tracking the current height of each. Recursion is taught on Day 15.

**Why it works.** At any x the combined height is the max of the two halves' heights; walking both point lists in x order and emitting the max when it changes produces exactly the combined key points [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def getSkyline(self, buildings: List[List[int]]) -> List[List[int]]:
        def merge(a, b):
            i = j = 0
            ha = hb = 0
            out = []
            while i < len(a) or j < len(b):
                if j == len(b) or (i < len(a) and a[i][0] < b[j][0]):
                    x, ha = a[i]
                    i += 1
                elif i == len(a) or b[j][0] < a[i][0]:
                    x, hb = b[j]
                    j += 1
                else:
                    x, ha = a[i]
                    hb = b[j][1]
                    i += 1
                    j += 1
                h = max(ha, hb)
                if not out or out[-1][1] != h:
                    out.append([x, h])
            return out

        def solve(lo, hi):
            if lo == hi:
                l, r, h = buildings[lo]
                return [[l, h], [r, 0]]
            mid = (lo + hi) // 2
            return merge(solve(lo, mid), solve(mid + 1, hi))

        return solve(0, len(buildings) - 1)
```

## Interview choice
Approach 1 [Likely]; it is the template for most "max over active intervals" sweeps.
