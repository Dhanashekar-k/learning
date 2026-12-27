# 994. Rotting Oranges: solutions

[LeetCode 994](https://leetcode.com/problems/rotting-oranges/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Simulate each minute with a full scan.

**Complexity.** Time O((m·n)^2), space O(m·n) [Certain].

```python
class Solution:
    def orangesRotting(self, grid: List[List[int]]) -> int:
        m, n, minutes = len(grid), len(grid[0]), 0
        while True:
            turn = [(r, c) for r in range(m) for c in range(n) if grid[r][c] == 1 and any(
                0 <= r + dr < m and 0 <= c + dc < n and grid[r + dr][c + dc] == 2
                for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))]
            if not turn:
                break
            for r, c in turn:
                grid[r][c] = 2
            minutes += 1
        return -1 if any(1 in row for row in grid) else minutes
```

## Approach 1: Multi-source BFS by levels
**Idea.** All rotten oranges start in the queue; each BFS level is one minute. Taught on Day 23.

**Why it works.** BFS from all sources at once gives each orange its distance to the nearest rotten orange, which is exactly the minute it rots; the answer is the largest such distance, or −1 if some fresh orange is unreachable [Certain].

**Complexity.** Time O(m·n), space O(m·n) [Certain].

```python
from collections import deque

class Solution:
    def orangesRotting(self, grid: List[List[int]]) -> int:
        m, n = len(grid), len(grid[0])
        q = deque((r, c) for r in range(m) for c in range(n) if grid[r][c] == 2)
        fresh = sum(row.count(1) for row in grid)
        minutes = 0
        while q and fresh:
            for _ in range(len(q)):
                r, c = q.popleft()
                for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                    if 0 <= nr < m and 0 <= nc < n and grid[nr][nc] == 1:
                        grid[nr][nc] = 2
                        fresh -= 1
                        q.append((nr, nc))
            minutes += 1
        return minutes if fresh == 0 else -1
```

## Interview choice
Approach 1 [Likely]; say "multi-source BFS" and why separate searches per source are unnecessary.
