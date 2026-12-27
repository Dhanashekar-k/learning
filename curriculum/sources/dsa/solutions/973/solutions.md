# 973. K Closest Points to Origin: solutions

[LeetCode 973](https://leetcode.com/problems/k-closest-points-to-origin/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker accepts any order and any valid choice among points tied at the boundary distance.

## Brute force
**Idea.** Sort by squared distance; take k.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:
        return sorted(points, key=lambda p: p[0] * p[0] + p[1] * p[1])[:k]
```

## Approach 1: Max-heap of size k
**Idea.** Keep the k closest so far; evict the farthest when a closer point arrives. Taught on Day 18.

**Why it works.** Invariant: after a prefix, the heap holds k points of that prefix with the smallest distances (ties broken arbitrarily). A new point belongs to the k closest exactly when it is closer than the farthest one kept [Certain].

**Complexity.** Time O(n log k), space O(k) [Certain].

```python
import heapq

class Solution:
    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:
        heap = []
        for x, y in points:
            d = x * x + y * y
            if len(heap) < k:
                heapq.heappush(heap, (-d, x, y))
            elif d < -heap[0][0]:
                heapq.heapreplace(heap, (-d, x, y))
        return [[x, y] for _, x, y in heap]
```

## Approach 2: Quickselect on distance
**Idea.** Partition by a random pivot distance into closer, equal and farther; keep the side that contains the k-th position. Quickselect is taught on Day 15.

**Why it works.** If the closer part has at least k points, all k answers are in it; if closer plus equal reaches k, take all closer points and enough equal ones; otherwise take all closer and equal points and continue in the farther part with the remaining count [Certain].

**Complexity.** Time O(n) expected, space O(n) [Certain].

```python
import random

class Solution:
    def kClosest(self, points: List[List[int]], k: int) -> List[List[int]]:
        pts = [(x * x + y * y, x, y) for x, y in points]
        out = []
        while k:
            pivot = random.choice(pts)[0]
            closer = [p for p in pts if p[0] < pivot]
            equal = [p for p in pts if p[0] == pivot]
            if k <= len(closer):
                pts = closer
            elif k <= len(closer) + len(equal):
                out += closer + equal[:k - len(closer)]
                k = 0
            else:
                out += closer + equal
                k -= len(closer) + len(equal)
                pts = [p for p in pts if p[0] > pivot]
        return [[x, y] for _, x, y in out]
```

## Interview choice
Approach 1 [Likely]; mention squared distances and the max-heap-of-size-k idea. Approach 2 is the expected O(n) follow-up.
