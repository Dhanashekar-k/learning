# 1882. Process Tasks Using Servers: solutions

[LeetCode 1882](https://leetcode.com/problems/process-tasks-using-servers/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Simulate with a clock, scanning servers for each task.

**Complexity.** Time O(n·m), space O(n) [Certain].

```python
class Solution:
    def assignTasks(self, servers: List[int], tasks: List[int]) -> List[int]:
        n = len(servers)
        free_at = [0] * n
        t, out = 0, []
        for j, d in enumerate(tasks):
            t = max(t, j)
            if all(free_at[i] > t for i in range(n)):
                t = min(free_at)
            i = min((i for i in range(n) if free_at[i] <= t), key=lambda i: (servers[i], i))
            free_at[i] = t + d
            out.append(i)
        return out
```

## Approach 1: Free heap and busy heap
**Idea.** Free servers by (weight, index); busy servers by (finish, weight, index). Heaps are taught on Day 18, event simulation on Day 38.

**Why it works.** Invariant: before assigning task j at time t, the free heap holds exactly the servers idle at t. Tasks are assigned in index order, each at the earliest time ≥ its arrival when some server is idle, to the idle server with the smallest (weight, index); the heap tops give exactly these choices [Certain].

**Complexity.** Time O((n + m) log n), space O(n) [Certain].

```python
import heapq

class Solution:
    def assignTasks(self, servers: List[int], tasks: List[int]) -> List[int]:
        free = [(w, i) for i, w in enumerate(servers)]
        heapq.heapify(free)
        busy = []
        t, out = 0, []
        for j, d in enumerate(tasks):
            t = max(t, j)
            while busy and busy[0][0] <= t:
                _, w, i = heapq.heappop(busy)
                heapq.heappush(free, (w, i))
            if not free:
                t = busy[0][0]
                while busy and busy[0][0] <= t:
                    _, w, i = heapq.heappop(busy)
                    heapq.heappush(free, (w, i))
            w, i = heapq.heappop(free)
            heapq.heappush(busy, (t + d, w, i))
            out.append(i)
        return out
```

## Interview choice
Approach 1 [Likely]; the clock-jump case is where most bugs are.
