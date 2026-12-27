# 209. Minimum Size Subarray Sum: solutions

[LeetCode 209](https://leetcode.com/problems/minimum-size-subarray-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** From each start, extend until the sum reaches the target.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def minSubArrayLen(self, target: int, nums: List[int]) -> int:
        n = len(nums)
        best = n + 1
        for i in range(n):
            s = 0
            for j in range(i, n):
                s += nums[j]
                if s >= target:
                    best = min(best, j - i + 1)
                    break
        return 0 if best == n + 1 else best
```

## Approach 1: Shrinking sliding window
**Idea.** Grow the window on the right; while it is valid, record its length and shrink from the left. Taught on Day 5.

**Why it works.** Invariant: after the shrink loop, `sum(nums[l..r]) < target`, and every left edge before `l` was recorded at the shortest valid length it can achieve with any right end up to `r`. Because values are positive, a later right end only makes windows starting at those edges longer, so they never need revisiting [Certain].

**Complexity.** Time O(n): each index enters and leaves once. Space O(1) [Certain].

```python
class Solution:
    def minSubArrayLen(self, target: int, nums: List[int]) -> int:
        l = s = 0
        best = len(nums) + 1
        for r, x in enumerate(nums):
            s += x
            while s >= target:
                best = min(best, r - l + 1)
                s -= nums[l]
                l += 1
        return 0 if best == len(nums) + 1 else best
```

## Approach 2: Prefix sums and binary search
**Idea.** With prefix sums `pre` (increasing, since values are positive), for each start `i` binary-search the first `j` with `pre[j] − pre[i] ≥ target`. Prefix sums are taught on Day 6, binary search on Day 10. This is the follow-up's O(n log n) method.

**Why it works.** `pre` is strictly increasing, so `pre[j] ≥ pre[i] + target` holds for a suffix of indices; the first such `j` gives the shortest window starting at `i` [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from bisect import bisect_left
from itertools import accumulate

class Solution:
    def minSubArrayLen(self, target: int, nums: List[int]) -> int:
        pre = [0] + list(accumulate(nums))
        n = len(nums)
        best = n + 1
        for i in range(n):
            j = bisect_left(pre, pre[i] + target, i + 1)
            if j <= n:
                best = min(best, j - i)
        return 0 if best == n + 1 else best
```

## Interview choice
Approach 1 [Likely], with the sentence "positive values make the left edge monotone". Give Approach 2 for the follow-up. If the interviewer then allows negative values, both break; the fix is a monotonic deque over prefix sums (LeetCode 862), which comes with Day 9's deque.
