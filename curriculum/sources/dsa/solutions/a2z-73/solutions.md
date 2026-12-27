# Aggressive Cows: solutions

[Aggressive Cows (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/aggressive-cows/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Every k-subset of the sorted stalls.

**Complexity.** Time O(C(n, k) · k), space O(k) [Certain].

```python
from itertools import combinations

class Solution:
    def aggressiveCows(self, stalls: List[int], k: int) -> int:
        s = sorted(stalls)
        return max(min(b - a for a, b in zip(c, c[1:])) for c in combinations(s, k))
```

## Approach 1: Binary search on the gap with greedy placement
**Idea.** Largest feasible minimum gap. Taught on Day 11.

**Why it works.** Greedy placement from the left fits the most cows for a gap d (placing a cow as early as possible never hurts later cows), and feasibility is monotone in d [Certain].

**Complexity.** Time O(n log n + n log D), space O(n) [Certain].

```python
class Solution:
    def aggressiveCows(self, stalls: List[int], k: int) -> int:
        s = sorted(stalls)

        def fits(d):
            count, last = 1, s[0]
            for x in s[1:]:
                if x - last >= d:
                    count += 1
                    last = x
            return count >= k

        lo, hi = 0, s[-1] - s[0]
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if fits(mid):
                lo = mid
            else:
                hi = mid - 1
        return lo
```

## Interview choice
Approach 1 [Likely].
