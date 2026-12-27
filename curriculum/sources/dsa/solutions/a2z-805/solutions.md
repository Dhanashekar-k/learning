# Painter's Partition: solutions

[The Painter's Partition Problem (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/the-painters-partition-problem1535/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Every placement of at most k − 1 cuts.

**Complexity.** Time exponential, space O(k) [Certain].

```python
from itertools import combinations

class Solution:
    def minTime(self, arr: List[int], k: int) -> int:
        n = len(arr)
        best = sum(arr)
        for c in range(min(k, n)):
            for cuts in combinations(range(1, n), c):
                b = (0,) + cuts + (n,)
                best = min(best, max(sum(arr[x:y]) for x, y in zip(b, b[1:])))
        return best
```

## Approach 1: Binary search on the time limit
**Idea.** Greedy painter count per limit. Taught on Day 11.

**Why it works.** Greedy assignment uses the fewest painters for a limit T, and that count is non-increasing in T; the smallest T needing at most k painters is the answer [Certain].

**Complexity.** Time O(n log Σ), space O(1) [Certain].

```python
class Solution:
    def minTime(self, arr: List[int], k: int) -> int:
        def painters(T):
            count, cur = 1, 0
            for x in arr:
                if cur + x > T:
                    count += 1
                    cur = 0
                cur += x
            return count

        lo, hi = max(arr), sum(arr)
        while lo < hi:
            mid = (lo + hi) // 2
            if painters(mid) <= k:
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Interview choice
Approach 1 [Likely].
