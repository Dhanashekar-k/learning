# 502. IPO: solutions

[LeetCode 502](https://leetcode.com/problems/ipo/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Each round, scan for the most profitable affordable project.

**Complexity.** Time O(k·n), space O(n) [Certain].

```python
class Solution:
    def findMaximizedCapital(self, k: int, w: int, profits: List[int], capital: List[int]) -> int:
        used = [False] * len(profits)
        for _ in range(k):
            best = -1
            for i in range(len(profits)):
                if not used[i] and capital[i] <= w and (best < 0 or profits[i] > profits[best]):
                    best = i
            if best < 0:
                break
            used[best] = True
            w += profits[best]
        return w
```

## Approach 1: Sort by capital, max-heap of unlocked profits
**Idea.** Unlock projects as w grows; always take the largest unlocked profit. Heaps are taught on Day 18.

**Why it works.** Taking the largest affordable profit maximises w after this round, and a larger w unlocks a superset of projects for every later round, so no other choice can lead to a better final capital (exchange argument) [Certain].

**Complexity.** Time O((n + k) log n), space O(n) [Certain].

```python
import heapq

class Solution:
    def findMaximizedCapital(self, k: int, w: int, profits: List[int], capital: List[int]) -> int:
        projects = sorted(zip(capital, profits))
        heap, p = [], 0
        for _ in range(k):
            while p < len(projects) and projects[p][0] <= w:
                heapq.heappush(heap, -projects[p][1])
                p += 1
            if not heap:
                break
            w -= heapq.heappop(heap)
        return w
```

## Interview choice
Approach 1 [Likely]; mention the early stop when nothing is affordable.
