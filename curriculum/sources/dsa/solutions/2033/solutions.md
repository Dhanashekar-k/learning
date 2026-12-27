# 2033. Minimum Operations to Make a Uni-Value Grid: solutions

[LeetCode 2033](https://leetcode.com/problems/minimum-operations-to-make-a-uni-value-grid/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every reachable target in the value range.

**Complexity.** Time O(N · (max − min) / x), space O(N) [Certain].

```python
class Solution:
    def minOperations(self, grid: List[List[int]], x: int) -> int:
        vals = [v for row in grid for v in row]
        r = vals[0] % x
        if any(v % x != r for v in vals):
            return -1
        return min(sum(abs(v - t) for v in vals) // x for t in range(min(vals), max(vals) + 1, x))
```

## Approach 1: Sort and take the median
**Idea.** Sum of distances to the median. Sorting is taught on Day 13.

**Why it works.** For a target t, moving it right by x changes the sum by x · (values ≤ t − values > t), which is ≥ 0 once t is at or past the median; symmetrically to the left. So a median minimises the sum. The median is a grid value, so it shares the remainder, and every |v − median| is a multiple of x [Certain].

**Complexity.** Time O(N log N), space O(N) [Certain].

```python
class Solution:
    def minOperations(self, grid: List[List[int]], x: int) -> int:
        vals = sorted(v for row in grid for v in row)
        r = vals[0] % x
        if any(v % x != r for v in vals):
            return -1
        med = vals[len(vals) // 2]
        return sum(abs(v - med) for v in vals) // x
```

## Approach 2: Counting the values to find the median
**Idea.** Values are at most 10^4, so a count array locates the median in O(N + V) without sorting.

**Why it works.** The median is the value where the running count first exceeds N // 2, the same element Approach 1 picks [Certain].

**Complexity.** Time O(N + V), space O(V) [Certain].

```python
class Solution:
    def minOperations(self, grid: List[List[int]], x: int) -> int:
        vals = [v for row in grid for v in row]
        r = vals[0] % x
        if any(v % x != r for v in vals):
            return -1
        cnt = [0] * (max(vals) + 1)
        for v in vals:
            cnt[v] += 1
        half, run, med = len(vals) // 2, 0, 0
        for v, c in enumerate(cnt):
            run += c
            if run > half:
                med = v
                break
        return sum(abs(v - med) for v in vals) // x
```

## Interview choice
Approach 1 [Likely], with the one-line median argument.
