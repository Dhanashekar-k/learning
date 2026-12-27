# 2226. Maximum Candies Allocated to K Children: solutions

[LeetCode 2226](https://leetcode.com/problems/maximum-candies-allocated-to-k-children/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every share size from the largest pile down.

**Complexity.** Time O(max(candies) · n), space O(1) [Certain].

```python
class Solution:
    def maximumCandies(self, candies: List[int], k: int) -> int:
        for x in range(max(candies), 0, -1):
            if sum(c // x for c in candies) >= k:
                return x
        return 0
```

## Approach 1: Binary search for the last feasible share
**Idea.** Feasibility of share x is `sum(c // x) ≥ k`; it is monotone, so binary-search the largest feasible x. Taught on Day 11.

**Why it works.** With share x, pile c serves exactly `c // x` children, and taking each child's share from one pile means the count is that sum. `c // x` does not increase as x grows, so the feasible shares are `1..x*` for some x* (possibly none). The loop keeps `lo` feasible or 0, and every value above `hi` infeasible; the upper mid guarantees progress when `lo = mid` [Certain].

**Complexity.** Time O(n log(max)), about 24 passes for 10^7, space O(1) [Certain].

```python
class Solution:
    def maximumCandies(self, candies: List[int], k: int) -> int:
        lo, hi = 0, max(candies)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if sum(c // mid for c in candies) >= k:
                lo = mid
            else:
                hi = mid - 1
        return lo
```

## Approach 2: The same search with a tighter upper bound
**Idea.** No share can exceed `total // k` (every served child takes x candies from the total), so search `[0, min(max(candies), total // k)]`; return 0 at once when `total < k`.

**Why it works.** The bound is necessary, so the answer lies in the smaller range; the search is otherwise identical [Certain].

**Complexity.** Time O(n log(min(max, total / k))), space O(1) [Certain]. For large k this cuts the number of passes sharply; it is the same algorithm, listed because the bound is worth saying in an interview.

```python
class Solution:
    def maximumCandies(self, candies: List[int], k: int) -> int:
        total = sum(candies)
        if total < k:
            return 0
        lo, hi = 1, min(max(candies), total // k)
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if sum(c // mid for c in candies) >= k:
                lo = mid
            else:
                hi = mid - 1
        return lo
```

## Interview choice
Approach 1 [Likely], saying aloud why the predicate is monotone and why the upper mid is needed; mention the `total // k` bound.
