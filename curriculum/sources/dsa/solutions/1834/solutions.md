# 1834. Single-Threaded CPU: solutions

[LeetCode 1834](https://leetcode.com/problems/single-threaded-cpu/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Rescan the unprocessed tasks at every step.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def getOrder(self, tasks: List[List[int]]) -> List[int]:
        left = set(range(len(tasks)))
        time, out = 0, []
        while left:
            ready = [i for i in left if tasks[i][0] <= time]
            if not ready:
                time = min(tasks[i][0] for i in left)
                continue
            i = min(ready, key=lambda j: (tasks[j][1], j))
            left.remove(i)
            out.append(i)
            time += tasks[i][1]
        return out
```

## Approach 1: Sort by arrival, heap by (processing, index)
**Idea.** Feed arrivals into a heap; serve from the heap. Heaps are taught on Day 18, event simulation on Day 38.

**Why it works.** Invariant: before each pick, the heap holds exactly the unprocessed tasks with enqueue ≤ time, so its minimum by (processing, index) is the task the rules choose. When nothing is waiting, the CPU idles until the next arrival, which the clock jump models [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
import heapq

class Solution:
    def getOrder(self, tasks: List[List[int]]) -> List[int]:
        n = len(tasks)
        order = sorted(range(n), key=lambda i: tasks[i][0])
        heap, out = [], []
        time = p = 0
        while len(out) < n:
            if not heap and time < tasks[order[p]][0]:
                time = tasks[order[p]][0]
            while p < n and tasks[order[p]][0] <= time:
                i = order[p]
                heapq.heappush(heap, (tasks[i][1], i))
                p += 1
            proc, i = heapq.heappop(heap)
            out.append(i)
            time += proc
        return out
```

## Interview choice
Approach 1 [Likely]; state the two orders (arrival, service) before coding.
