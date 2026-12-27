# Minimize Max Distance to Gas Station: solutions

[Minimize Max Distance to Gas Station (LeetCode 774, Striver A2Z item)](https://leetcode.com/problems/minimize-max-distance-to-gas-station/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Answers are compared with an absolute tolerance of 1e-6.

## Brute force
**Idea.** Give stations one at a time to the gap with the largest current piece.

**Complexity.** Time O(k log n), space O(n) [Certain].

```python
import heapq

class Solution:
    def minmaxGasDist(self, stations: List[int], k: int) -> float:
        heap = [(-(b - a), b - a, 1) for a, b in zip(stations, stations[1:])]
        heapq.heapify(heap)
        for _ in range(k):
            _, gap, parts = heapq.heappop(heap)
            heapq.heappush(heap, (-gap / (parts + 1), gap, parts + 1))
        return -heap[0][0]
```

## Approach 1: Binary search on the real-valued answer
**Idea.** Count stations needed for a candidate maximum. Taught on Day 11.

**Why it works.** To make every piece of a gap at most D, the gap needs exactly ceil(gap / D) − 1 new stations, and spreading them evenly achieves it; the total is non-increasing in D, so feasibility is monotone [Certain].

**Complexity.** Time O(n · 60), space O(n) [Certain].

```python
import math

class Solution:
    def minmaxGasDist(self, stations: List[int], k: int) -> float:
        gaps = [b - a for a, b in zip(stations, stations[1:])]
        lo, hi = 0.0, float(max(gaps))
        for _ in range(60):
            mid = (lo + hi) / 2
            need = sum(math.ceil(g / mid) - 1 for g in gaps)
            if need <= k:
                hi = mid
            else:
                lo = mid
        return hi
```

## Interview choice
Approach 1 [Likely]; the heap version is the natural first idea and is worth mentioning.
