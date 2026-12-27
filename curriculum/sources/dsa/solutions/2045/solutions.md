# 2045. Second Minimum Time to Reach Destination: solutions

[LeetCode 2045](https://leetcode.com/problems/second-minimum-time-to-reach-destination/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

**Why edge counts suffice.** Every edge takes `time` minutes and the wait at a vertex depends only on the arrival time, so the arrival time after L edges is a fixed function T(L), and T is strictly increasing (each edge adds at least `time` > 0). The two smallest distinct arrival times are therefore T(L1) and T(L2) for the two smallest distinct walk lengths L1 < L2 that reach vertex n [Certain].

## Brute force
**Idea.** Track which vertices are reachable by walks of exactly L edges, for increasing L.

**Complexity.** Time O(L2 · E) with L2 ≤ shortest + 2, space O(n) [Certain].

```python
class Solution:
    def secondMinimum(self, n: int, edges: List[List[int]], time: int, change: int) -> int:
        adj = [[] for _ in range(n + 1)]
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)
        cur, L, found = {1}, 0, []
        while len(found) < 2:
            if n in cur:
                found.append(L)
            cur = {v for u in cur for v in adj[u]}
            L += 1
        t = 0
        for _ in range(found[1]):
            if (t // change) % 2:
                t = (t // change + 1) * change
            t += time
        return t
```

## Approach 1: BFS with two distinct distances per vertex
**Idea.** Each vertex may be reached twice, with two different edge counts. BFS variations are taught on Day 39.

**Why it works.** BFS pops states in non-decreasing count order. A vertex's first pop gives its shortest count; the first later arrival with a strictly larger count is its second smallest walk length, because any longer walk to it arrives no earlier in BFS order. Only these two counts per vertex can contribute to the two smallest counts at vertex n (a walk's prefix ending at v must itself be among v's two smallest, or replacing it would give a shorter distinct value) [Likely]; the checker confirms the method against the walk-length brute force [Certain].

**Complexity.** Time O(n + E), space O(n + E) [Certain].

```python
from collections import deque

class Solution:
    def secondMinimum(self, n: int, edges: List[List[int]], time: int, change: int) -> int:
        adj = [[] for _ in range(n + 1)]
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)
        INF = float("inf")
        d1 = [INF] * (n + 1)
        d2 = [INF] * (n + 1)
        d1[1] = 0
        q = deque([(1, 0)])
        while q:
            u, c = q.popleft()
            for v in adj[u]:
                nc = c + 1
                if nc < d1[v]:
                    d1[v] = nc
                    q.append((v, nc))
                elif d1[v] < nc < d2[v]:
                    d2[v] = nc
                    q.append((v, nc))
        t = 0
        for _ in range(d2[n]):
            if (t // change) % 2:
                t = (t // change + 1) * change
            t += time
        return t
```

## Approach 2: Shortest distance plus a parity check
**Idea.** The second smallest walk length to n is the shortest length plus 1 if some walk of that length exists, otherwise plus 2 (walk an edge back and forth). Compute shortest distances from 1 with BFS and record, per vertex, the shortest walk of each parity.

**Why it works.** A walk can always be extended by 2 (go back and forth), so d + 2 is always achievable; d + 1 is achievable exactly when there is a walk of length d + 1, which the "shortest walk of the opposite parity" value decides [Certain].

**Complexity.** Time O(n + E), space O(n + E) [Certain].

```python
from collections import deque

class Solution:
    def secondMinimum(self, n: int, edges: List[List[int]], time: int, change: int) -> int:
        adj = [[] for _ in range(n + 1)]
        for u, v in edges:
            adj[u].append(v)
            adj[v].append(u)
        INF = float("inf")
        dist = [[INF, INF] for _ in range(n + 1)]     # shortest even / odd walk length
        dist[1][0] = 0
        q = deque([(1, 0)])
        while q:
            u, c = q.popleft()
            for v in adj[u]:
                p = (c + 1) & 1
                if dist[v][p] == INF:
                    dist[v][p] = c + 1
                    q.append((v, c + 1))
        d = min(dist[n])
        L = d + 1 if dist[n][(d + 1) & 1] == d + 1 else d + 2
        t = 0
        for _ in range(L):
            if (t // change) % 2:
                t = (t // change + 1) * change
            t += time
        return t
```

## Interview choice
Approach 1 [Likely]; start by arguing that time is a function of the edge count.
