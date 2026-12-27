# Shortest Job First: solutions

[Shortest Job First (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/shortest-job-first/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** All orders.

**Complexity.** Time O(n! · n), space O(n) [Certain].

```python
from itertools import permutations

class Solution:
    def shortestJobFirst(self, bt: List[int]) -> int:
        best = None
        for order in permutations(bt):
            t = wait = 0
            for b in order:
                wait += t
                t += b
            best = wait if best is None else min(best, wait)
        return best // len(bt)
```

## Approach 1: Sort and prefix sums
**Idea.** Shortest first. Greedy is taught on Day 32.

**Why it works.** Swapping adjacent jobs a > b (a first) changes the total wait by b − a < 0, so any order with an inversion can be improved; the sorted order has none [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def shortestJobFirst(self, bt: List[int]) -> int:
        t = wait = 0
        for b in sorted(bt):
            wait += t
            t += b
        return wait // len(bt)
```

## Interview choice
Approach 1 [Likely].
