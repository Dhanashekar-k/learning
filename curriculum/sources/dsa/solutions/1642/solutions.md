# 1642. Furthest Building You Can Reach: solutions

[LeetCode 1642](https://leetcode.com/problems/furthest-building-you-can-reach/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** At every climb, branch on bricks or ladder; return the furthest index reached.

**Complexity.** Time O(2^c) for c climbs, space O(n) [Certain].

```python
class Solution:
    def furthestBuilding(self, heights: List[int], bricks: int, ladders: int) -> int:
        n = len(heights)

        def go(i, b, l):
            while i < n - 1 and heights[i + 1] <= heights[i]:
                i += 1
            if i == n - 1:
                return i
            d = heights[i + 1] - heights[i]
            best = i
            if b >= d:
                best = max(best, go(i + 1, b - d, l))
            if l > 0:
                best = max(best, go(i + 1, b, l - 1))
            return best

        return go(0, bricks, ladders)
```

## Approach 1: Greedy with a min-heap of ladder climbs
**Idea.** Tentatively give every climb a ladder; when ladders run out, convert the smallest ladder climb to bricks. Heaps are taught on Day 18.

**Why it works.** To reach index j, the cheapest plan uses ladders on the L largest climbs before j and bricks on the rest (swapping a ladder from a smaller to a larger climb never costs more bricks). The heap holds exactly the L largest climbs so far, and `bricks` has been reduced by the sum of the others; so index i + 1 is reachable exactly when bricks stay non-negative [Certain].

**Complexity.** Time O(n log L), space O(L) [Certain].

```python
import heapq

class Solution:
    def furthestBuilding(self, heights: List[int], bricks: int, ladders: int) -> int:
        heap = []
        for i in range(len(heights) - 1):
            d = heights[i + 1] - heights[i]
            if d <= 0:
                continue
            heapq.heappush(heap, d)
            if len(heap) > ladders:
                bricks -= heapq.heappop(heap)
                if bricks < 0:
                    return i
        return len(heights) - 1
```

## Approach 2: Binary search on the reachable index
**Idea.** Index j is reachable iff the climbs before j, minus their L largest, sum to at most `bricks`; this is monotone in j, so binary-search the largest reachable j. Binary search on the answer is taught on Day 11.

**Why it works.** The same cheapest-plan argument decides reachability of a fixed j; reaching j implies reaching every earlier index [Certain].

**Complexity.** Time O(n log^2 n) (sorting the climbs in each check), space O(n) [Certain].

```python
class Solution:
    def furthestBuilding(self, heights: List[int], bricks: int, ladders: int) -> int:
        climbs = [max(0, heights[i + 1] - heights[i]) for i in range(len(heights) - 1)]

        def ok(j):
            c = sorted(climbs[:j], reverse=True)
            return sum(c[ladders:]) <= bricks

        lo, hi = 0, len(heights) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if ok(mid):
                lo = mid
            else:
                hi = mid - 1
        return lo
```

## Interview choice
Approach 1 [Likely]. Explain the exchange argument (ladders on the largest climbs) before coding.
