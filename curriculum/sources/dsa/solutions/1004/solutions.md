# 1004. Max Consecutive Ones III: solutions

[LeetCode 1004](https://leetcode.com/problems/max-consecutive-ones-iii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** From each start, extend while the window holds at most k zeros.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def longestOnes(self, nums: List[int], k: int) -> int:
        n = len(nums)
        best = 0
        for i in range(n):
            zeros = 0
            for j in range(i, n):
                zeros += nums[j] == 0
                if zeros > k:
                    break
                best = max(best, j - i + 1)
        return best
```

## Approach 1: Shrinking window with at most k zeros
**Idea.** Grow the window; while it holds more than k zeros, shrink from the left. Taught on Day 5.

**Why it works.** Invariant: after shrinking, `[l, r]` contains at most k zeros and no window ending at `r` with that property starts before `l` (the left edge moves only when the window is invalid, and a window that is invalid stays invalid when extended to the left) [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def longestOnes(self, nums: List[int], k: int) -> int:
        l = zeros = best = 0
        for r, x in enumerate(nums):
            if x == 0:
                zeros += 1
            while zeros > k:
                if nums[l] == 0:
                    zeros -= 1
                l += 1
            best = max(best, r - l + 1)
        return best
```

## Approach 2: Non-shrinking window
**Idea.** Replace the `while` with an `if`: when the window becomes invalid, move `l` by one so the window slides at its current length instead of shrinking. The final window length is the answer.

**Why it works.** The window length never decreases and grows only when the window is valid after adding `nums[r]`; any window it slides through has a length already achieved by a valid window, so the final length equals the maximum valid length [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def longestOnes(self, nums: List[int], k: int) -> int:
        l = 0
        for x in nums:
            k -= x == 0
            if k < 0:
                k += nums[l] == 0
                l += 1
        return len(nums) - l
```

## Approach 3: Prefix zero counts and binary search
**Idea.** Let `z[i]` be the number of zeros in `nums[:i]`. For each right end `r`, binary-search the smallest `l` with `z[r + 1] − z[l] ≤ k`. Prefix sums are taught on Day 6, binary search on Day 10.

**Why it works.** `z` is non-decreasing, so the valid left edges for a fixed `r` form a suffix of indices, and the first one gives the longest window [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from bisect import bisect_left

class Solution:
    def longestOnes(self, nums: List[int], k: int) -> int:
        z = [0]
        for x in nums:
            z.append(z[-1] + (x == 0))
        best = 0
        for r in range(len(nums)):
            l = bisect_left(z, z[r + 1] - k, 0, r + 1)
            best = max(best, r - l + 1)
        return best
```

## Interview choice
Approach 1 [Likely]: it is the template "longest window with at most k bad elements", which also solves 1493 (k = 1, minus one) and 424 (bad = not the majority letter). Mention Approach 2 as a neat variant if asked.
