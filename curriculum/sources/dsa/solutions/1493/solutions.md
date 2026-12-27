# 1493. Longest Subarray of 1's After Deleting One Element: solutions

[LeetCode 1493](https://leetcode.com/problems/longest-subarray-of-1s-after-deleting-one-element/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try deleting each index and measure the longest run of 1s among the rest.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def longestSubarray(self, nums: List[int]) -> int:
        best = 0
        for skip in range(len(nums)):
            run = 0
            for i, x in enumerate(nums):
                if i == skip:
                    continue
                run = run + 1 if x == 1 else 0
                best = max(best, run)
        return best
```

## Approach 1: Sliding window with at most one zero
**Idea.** Grow the window to the right; when it holds two zeros, shrink from the left until it holds one. The answer is the largest window length minus one. Taught on Day 5.

**Why it works.** Invariant: after shrinking, `[l, r]` contains at most one zero and no window ending at `r` with that property starts left of `l` (the left edge only moves when it must). Deleting the zero, or any element when there is none, leaves `r - l` ones, and every valid answer is such a window [Certain].

**Complexity.** Time O(n): each index enters and leaves the window once. Space O(1) [Certain].

```python
class Solution:
    def longestSubarray(self, nums: List[int]) -> int:
        l = zeros = best = 0
        for r, x in enumerate(nums):
            if x == 0:
                zeros += 1
            while zeros > 1:
                if nums[l] == 0:
                    zeros -= 1
                l += 1
            best = max(best, r - l)
        return best
```

## Approach 2: Previous run plus current run
**Idea.** Keep two counters: `cur`, the run of 1s ending here, and `prev`, the run just before the most recent zero. At a zero, `prev = cur` and `cur = 0`; the candidate at each 1 is `prev + cur`.

**Why it works.** Deleting the most recent zero joins exactly the run before it (`prev`) and the run after it (`cur`). Two zeros in a row reset `prev` to 0 because the run between them is empty. If the array has no zero, a 1 must be deleted, giving n - 1 [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def longestSubarray(self, nums: List[int]) -> int:
        prev = cur = best = 0
        for x in nums:
            if x == 1:
                cur += 1
            else:
                prev, cur = cur, 0
            best = max(best, prev + cur)
        return best - 1 if best == len(nums) else best
```

## Approach 3: Runs to the left and to the right of every index
**Idea.** Precompute `left[i]`, the run of 1s ending at `i`, and `right[i]`, the run starting at `i`. Deleting index `i` gives `left[i-1] + right[i+1]`. Prefix arrays are taught on Day 6.

**Why it works.** After deleting `i`, the longest run through the gap is the run ending at `i - 1` joined with the run starting at `i + 1`; any run not touching the gap is at most one of those two, so taking the maximum over all `i` covers every case [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. Longer than Approach 2, but it is the form that generalises to "delete one element, then answer a query" problems.

```python
class Solution:
    def longestSubarray(self, nums: List[int]) -> int:
        n = len(nums)
        left, right = [0] * n, [0] * n
        for i in range(n):
            left[i] = (left[i - 1] + 1 if i else 1) if nums[i] else 0
        for i in range(n - 1, -1, -1):
            right[i] = (right[i + 1] + 1 if i + 1 < n else 1) if nums[i] else 0
        best = 0
        for i in range(n):
            a = left[i - 1] if i > 0 else 0
            b = right[i + 1] if i + 1 < n else 0
            best = max(best, a + b)
        return best
```

## Interview choice
Approach 1 [Likely]: it is the general "at most k bad elements" window (here k = 1), so the same code answers the follow-up "delete up to k zeros" by changing one number. Mention Approach 2 as the O(1)-state special case and watch the all-ones correction.
