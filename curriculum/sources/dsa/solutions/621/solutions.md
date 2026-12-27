# 621. Task Scheduler: solutions

[LeetCode 621](https://leetcode.com/problems/task-scheduler/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Breadth-first search over states: for each task type still pending, its remaining count and how many units it must still wait. Each step runs one available type or idles. The first time all counts reach zero, the number of steps is the minimum.

**Complexity.** Time and space exponential in the number of types and counts [Certain]. Exact, so it serves as the reference.

```python
from collections import Counter, deque

class Solution:
    def leastInterval(self, tasks: List[str], n: int) -> int:
        start = tuple(sorted((c, 0) for c in Counter(tasks).values()))
        seen, q = {start}, deque([(start, 0)])
        while q:
            state, t = q.popleft()
            if not state:
                return t
            options = [None] + [i for i, (c, w) in enumerate(state) if w == 0]
            for pick in options:
                nxt = []
                for i, (c, w) in enumerate(state):
                    if i == pick:
                        if c > 1:
                            nxt.append((c - 1, n))
                    else:
                        nxt.append((c, max(w - 1, 0)))
                key = tuple(sorted(nxt))
                if key not in seen:
                    seen.add(key)
                    q.append((key, t + 1))
        return -1
```

## Approach 1: Counting formula
**Idea.** The most frequent task sets a skeleton of `m − 1` full frames of length n + 1 plus a final row of the `numMax` top tasks; if there are more tasks than slots, no idling is needed. Greedy counting is taught alongside heaps on Day 18.

**Why it works.** Lower bounds: every task takes a unit, so at least `len(tasks)`; a task with count m needs at least `(m − 1)(n + 1) + 1` units, and every other top-count task needs its last run after that one's last frame starts, adding `numMax − 1`. Upper bound: fill the frames column by column with tasks in decreasing count order; equal letters land at least n + 1 apart, and if slots run out, widening frames removes all idles, giving exactly `len(tasks)` [Likely] (standard argument; the checker confirms it against the exact search on random inputs) [Certain].

**Complexity.** Time O(T), space O(1) (26 counters) [Certain].

```python
from collections import Counter

class Solution:
    def leastInterval(self, tasks: List[str], n: int) -> int:
        counts = Counter(tasks).values()
        m = max(counts)
        num_max = sum(1 for c in counts if c == m)
        return max(len(tasks), (m - 1) * (n + 1) + num_max)
```

## Approach 2: Max-heap simulation with a cooldown queue
**Idea.** Each unit, run the available task with the most remaining runs; put it in a cooldown queue until time `t + n`. Heaps are taught on Day 18.

**Why it works.** Running the most frequent available task first never hurts: it postpones idling as long as possible, and it matches the counting bound [Likely]; the checker confirms it against the exact search [Certain].

**Complexity.** Time O(T log 26) plus idle units (at most O(T·n) units are stepped through here, one per time unit), space O(26) [Certain]. Useful when the actual schedule is needed.

```python
import heapq
from collections import Counter, deque

class Solution:
    def leastInterval(self, tasks: List[str], n: int) -> int:
        heap = [-c for c in Counter(tasks).values()]
        heapq.heapify(heap)
        cooling, t = deque(), 0
        while heap or cooling:
            t += 1
            if heap:
                c = heapq.heappop(heap) + 1
                if c:
                    cooling.append((c, t + n))
            if cooling and cooling[0][1] == t:
                heapq.heappush(heap, cooling.popleft()[0])
        return t
```

## Interview choice
Approach 2 [Likely] if the interviewer expects the heap pattern; then derive Approach 1 as the O(T) formula. State both lower bounds before the formula.
