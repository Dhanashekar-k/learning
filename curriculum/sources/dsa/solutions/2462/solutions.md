# 2462. Total Cost to Hire K Workers: solutions

[LeetCode 2462](https://leetcode.com/problems/total-cost-to-hire-k-workers/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Simulate each round on the remaining list.

**Complexity.** Time O(k · n), space O(n) [Certain].

```python
class Solution:
    def totalCost(self, costs: List[int], k: int, candidates: int) -> int:
        rest = list(costs)
        total = 0
        for _ in range(k):
            m = len(rest)
            visible = set(range(min(candidates, m))) | set(range(max(0, m - candidates), m))
            i = min(visible, key=lambda j: (rest[j], j))
            total += rest.pop(i)
        return total
```

## Approach 1: Two heaps and two pointers
**Idea.** One min-heap per window; refill from the middle. Heaps are taught on Day 18.

**Why it works.** Invariant: the front heap holds exactly the remaining workers among the first `candidates`, the back heap those among the last `candidates`, with no worker in both. Hiring removes one worker from one window, and the next unseen worker on that side moves in, which is exactly how the windows change. Every front index is smaller than every back index, so the front wins ties [Certain].

**Complexity.** Time O((k + candidates) log candidates), space O(candidates) [Certain].

```python
import heapq

class Solution:
    def totalCost(self, costs: List[int], k: int, candidates: int) -> int:
        n = len(costs)
        lo, hi = 0, n - 1
        front, back = [], []
        while lo <= hi and len(front) < candidates:
            heapq.heappush(front, costs[lo])
            lo += 1
        while lo <= hi and len(back) < candidates:
            heapq.heappush(back, costs[hi])
            hi -= 1
        total = 0
        for _ in range(k):
            if back and (not front or back[0] < front[0]):
                total += heapq.heappop(back)
                if lo <= hi:
                    heapq.heappush(back, costs[hi])
                    hi -= 1
            else:
                total += heapq.heappop(front)
                if lo <= hi:
                    heapq.heappush(front, costs[lo])
                    lo += 1
        return total
```

## Approach 2: One heap of (cost, index)
**Idea.** Push both windows into one heap keyed by (cost, index); after hiring, push the next unseen worker from the side the hired worker came from.

**Why it works.** The heap order (cost, then index) is exactly the hiring rule, and the side is known from the index (indices < lo are front, > hi are back) [Certain].

**Complexity.** Time O((k + candidates) log candidates), space O(candidates) [Certain].

```python
import heapq

class Solution:
    def totalCost(self, costs: List[int], k: int, candidates: int) -> int:
        n = len(costs)
        heap = []
        lo, hi = 0, n - 1
        while lo <= hi and lo < candidates:
            heap.append((costs[lo], lo))
            lo += 1
        while lo <= hi and n - 1 - hi < candidates:
            heap.append((costs[hi], hi))
            hi -= 1
        heapq.heapify(heap)
        total = 0
        for _ in range(k):
            c, i = heapq.heappop(heap)
            total += c
            if lo <= hi:
                if i < lo:
                    heapq.heappush(heap, (costs[lo], lo))
                    lo += 1
                else:
                    heapq.heappush(heap, (costs[hi], hi))
                    hi -= 1
        return total
```

## Interview choice
Approach 1 [Likely]; say up front how you avoid double-counting when the windows overlap.
