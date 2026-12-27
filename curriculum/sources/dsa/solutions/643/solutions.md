# 643. Maximum Average Subarray I: solutions

[LeetCode 643](https://leetcode.com/problems/maximum-average-subarray-i/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Sum every window of length k from scratch.

**Complexity.** Time O(n·k), space O(1) [Certain].

```python
class Solution:
    def findMaxAverage(self, nums: List[int], k: int) -> float:
        best = None
        for i in range(len(nums) - k + 1):
            s = 0
            for j in range(i, i + k):
                s += nums[j]
            if best is None or s > best:
                best = s
        return best / k
```

## Approach 1: Fixed-size sliding window
**Idea.** Keep the current window's sum; each step adds the entering element and subtracts the leaving one. Taught on Day 5.

**Why it works.** Invariant: after step `i`, `s = sum(nums[i − k + 1 .. i])`, because the update removes exactly the element that left. Comparing integer sums and dividing once at the end gives the maximum average without rounding drift [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def findMaxAverage(self, nums: List[int], k: int) -> float:
        s = sum(nums[:k])
        best = s
        for i in range(k, len(nums)):
            s += nums[i] - nums[i - k]
            if s > best:
                best = s
        return best / k
```

## Approach 2: Prefix sums
**Idea.** Build `pre` with `pre[0] = 0`; every window sum is `pre[i + k] − pre[i]`. Prefix sums are taught on Day 6.

**Why it works.** `pre[j]` is the sum of the first j elements, so the difference of two prefixes is the sum of the elements between them [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. The same speed with more memory; it pays off when many different window lengths are queried.

```python
from itertools import accumulate

class Solution:
    def findMaxAverage(self, nums: List[int], k: int) -> float:
        pre = [0] + list(accumulate(nums))
        return max(pre[i + k] - pre[i] for i in range(len(nums) - k + 1)) / k
```

## Interview choice
Approach 1 [Likely]: O(1) memory and the simplest window. Say "compare sums, divide once" to show you thought about floating point.
