# 1765. Map of Highest Peak: solutions

[LeetCode 1765](https://leetcode.com/problems/map-of-highest-peak/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Manhattan distance to the nearest water cell, by scanning.

**Complexity.** Time O(mn · W), space O(mn) [Certain].

```python
class Solution:
    def highestPeak(self, isWater: List[List[int]]) -> List[List[int]]:
        m, n = len(isWater), len(isWater[0])
        water = [(r, c) for r in range(m) for c in range(n) if isWater[r][c]]
        return [[min(abs(r - a) + abs(c - b) for a, b in water) for c in range(n)] for r in range(m)]
```

## Approach 1: Multi-source BFS
**Idea.** Grow outward from all water at once. Multi-source BFS is taught on Day 23.

**Why it works.** Neighbouring heights differ by at most 1, so any cell is at most its grid distance from the nearest water. BFS from all water cells assigns exactly that distance, and neighbouring distances differ by at most 1, so the assignment is valid and every cell attains its upper bound [Certain]. On an open grid the BFS distance equals the Manhattan distance used by the brute force.

**Complexity.** Time O(mn), space O(mn) [Certain].

```python
from collections import deque

class Solution:
    def highestPeak(self, isWater: List[List[int]]) -> List[List[int]]:
        m, n = len(isWater), len(isWater[0])
        h = [[-1] * n for _ in range(m)]
        q = deque()
        for r in range(m):
            for c in range(n):
                if isWater[r][c]:
                    h[r][c] = 0
                    q.append((r, c))
        while q:
            r, c = q.popleft()
            nh = h[r][c] + 1
            for a, b in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= a < m and 0 <= b < n and h[a][b] < 0:
                    h[a][b] = nh
                    q.append((a, b))
        return h
```

## Interview choice
Approach 1 [Likely].
