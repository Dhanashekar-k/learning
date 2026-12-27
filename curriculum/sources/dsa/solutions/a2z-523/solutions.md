# Minimum multiplications to reach end: solutions

[Minimum Multiplications to reach End (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/minimum-multiplications-to-reach-end/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Dijkstra over residues.

**Complexity.** Time O(10^5 · n · log), space O(10^5) [Certain].

```python
import heapq

class Solution:
    def minimumMultiplications(self, arr: List[int], start: int, end: int) -> int:
        MOD = 100000
        dist = {start: 0}
        heap = [(0, start)]
        while heap:
            d, u = heapq.heappop(heap)
            if u == end:
                return d
            if d > dist[u]:
                continue
            for a in arr:
                v = u * a % MOD
                if d + 1 < dist.get(v, float("inf")):
                    dist[v] = d + 1
                    heapq.heappush(heap, (d + 1, v))
        return -1
```

## Approach 1: BFS over residues
**Idea.** Unit steps, so a FIFO queue suffices. BFS shortest paths are taught on Day 23.

**Why it works.** With unit weights BFS processes residues in nondecreasing step count, so the first time end is reached the count is minimal [Certain].

**Complexity.** Time O(10^5 · n), space O(10^5) [Certain].

```python
from collections import deque

class Solution:
    def minimumMultiplications(self, arr: List[int], start: int, end: int) -> int:
        MOD = 100000
        if start == end:
            return 0
        dist = [-1] * MOD
        dist[start] = 0
        q = deque([start])
        while q:
            u = q.popleft()
            for a in arr:
                v = u * a % MOD
                if dist[v] < 0:
                    dist[v] = dist[u] + 1
                    if v == end:
                        return dist[v]
                    q.append(v)
        return -1
```

## Interview choice
Approach 1 [Likely]; say why Dijkstra is not needed.
