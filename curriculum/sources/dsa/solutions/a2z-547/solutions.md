# Job sequencing Problem: solutions

[Job Sequencing Problem (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/job-sequencing-problem-1587115620/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** All subsets with a feasibility check.

**Complexity.** Time O(2^n · n log n), space O(n) [Certain].

```python
class Solution:
    def jobSequencing(self, deadline: List[int], profit: List[int]) -> List[int]:
        n = len(deadline)
        best = [0, 0]
        for mask in range(1 << n):
            ds = sorted(deadline[i] for i in range(n) if mask >> i & 1)
            if all(d >= k + 1 for k, d in enumerate(ds)):
                p = sum(profit[i] for i in range(n) if mask >> i & 1)
                if p > best[1] or (p == best[1] and len(ds) > best[0]):
                    best = [len(ds), p]
        return best
```

## Approach 1: Profit order with union-find over slots
**Idea.** Latest free slot ≤ deadline. Union-find is taught on Day 25.

**Why it works.** Feasible job sets form a matroid, so greedy by profit gives a maximum-profit set; the latest-free-slot rule keeps every taken set feasible whenever any placement would. With positive profits every maximum-profit set has the same size, so the count is well defined [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def jobSequencing(self, deadline: List[int], profit: List[int]) -> List[int]:
        D = max(deadline)
        parent = list(range(D + 1))

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x

        count = total = 0
        for p, d in sorted(zip(profit, deadline), reverse=True):
            s = find(min(d, D))
            if s > 0:
                parent[s] = s - 1
                count += 1
                total += p
        return [count, total]
```

## Approach 2: Deadline order with a min-heap
**Idea.** Keep the best jobs that fit so far. Heaps are taught on Day 18.

**Why it works.** Scanning by deadline, the heap holds a feasible set of at most d jobs among those with deadline ≤ d; when it overflows, dropping the smallest profit keeps the best feasible set [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
import heapq

class Solution:
    def jobSequencing(self, deadline: List[int], profit: List[int]) -> List[int]:
        heap = []
        for d, p in sorted(zip(deadline, profit)):
            heapq.heappush(heap, p)
            if len(heap) > d:
                heapq.heappop(heap)
        return [len(heap), sum(heap)]
```

## Interview choice
Approach 2 is shorter; Approach 1 is the textbook answer [Likely].
