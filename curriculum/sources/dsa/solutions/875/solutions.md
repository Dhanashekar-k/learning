# 875. Koko Eating Bananas: solutions

[LeetCode 875](https://leetcode.com/problems/koko-eating-bananas/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try speeds 1, 2, 3, ... until the hours fit.

**Complexity.** Time O(max(piles)·n), space O(1) [Certain].

```python
class Solution:
    def minEatingSpeed(self, piles: List[int], h: int) -> int:
        k = 1
        while sum((p + k - 1) // k for p in piles) > h:
            k += 1
        return k
```

## Approach 1: Binary search on the speed
**Idea.** Find the first speed whose required hours fit, over `[1, max(piles)]`. Taught on Day 11.

**Why it works.** `hours(k)` is non-increasing in k, so "fits" is false for small k and true from some point on. The invariant (everything below `lo` fails, everything from `hi` on fits) holds initially because `max(piles)` fits when h ≥ n, and each step halves the gap [Certain].

**Complexity.** Time O(n log max(piles)), space O(1) [Certain].

```python
class Solution:
    def minEatingSpeed(self, piles: List[int], h: int) -> int:
        lo, hi = 1, max(piles)
        while lo < hi:
            mid = (lo + hi) // 2
            if sum((p + mid - 1) // mid for p in piles) <= h:
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Approach 2: Tighter search bounds
**Idea.** The same search with a better lower bound: `lo = max(1, ceil(total / h))`, since at speed k at most k·h bananas can be eaten in h hours; `hi = max(piles)` as before.

**Why it works.** In h hours at speed k at most k·h bananas are eaten, so k ≥ total / h is necessary; the monotone predicate and invariant are unchanged [Certain].

**Complexity.** Time O(n log(max/ (total/h))), space O(1) [Certain]. Fewer iterations in practice; the same worst case.

```python
class Solution:
    def minEatingSpeed(self, piles: List[int], h: int) -> int:
        lo = max(1, (sum(piles) + h - 1) // h)
        hi = max(piles)
        while lo < hi:
            mid = (lo + hi) // 2
            if sum((p + mid - 1) // mid for p in piles) <= h:
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Interview choice
Approach 1 [Likely]: name the pattern ("binary search on the answer, because feasibility is monotone"), state the bounds and why `max(piles)` always works, then write the ceiling division carefully.
