# 630. Course Schedule III: solutions

[LeetCode 630](https://leetcode.com/problems/course-schedule-iii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every subset, checked in deadline order.

**Complexity.** Time O(2^n · n log n), space O(n) [Certain].

```python
class Solution:
    def scheduleCourse(self, courses: List[List[int]]) -> int:
        n, best = len(courses), 0
        order = sorted(range(n), key=lambda i: courses[i][1])
        for mask in range(1 << n):
            t, ok = 0, True
            for i in order:
                if mask >> i & 1:
                    t += courses[i][0]
                    if t > courses[i][1]:
                        ok = False
                        break
            if ok:
                best = max(best, bin(mask).count("1"))
        return best
```

## Approach 1: Deadline order with a max-heap of durations
**Idea.** Take every course; if over the deadline, drop the longest taken. Taught on Day 38.

**Why it works.** A set of courses is feasible exactly when taking them in deadline order meets every deadline (exchange argument: swapping two adjacent out-of-order courses never hurts). Invariant: after processing the first i courses by deadline, the heap holds a feasible set of maximum size and, among those, minimum total duration. Adding course i + 1 and, if infeasible, removing the longest keeps both properties: the size is the best possible, and removing the largest duration minimises the total [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
import heapq

class Solution:
    def scheduleCourse(self, courses: List[List[int]]) -> int:
        heap, total = [], 0
        for d, last in sorted(courses, key=lambda c: c[1]):
            heapq.heappush(heap, -d)
            total += d
            if total > last:
                total += heapq.heappop(heap)
        return len(heap)
```

## Interview choice
Approach 1 [Likely]; the exchange argument for "drop the longest" is what to explain.
