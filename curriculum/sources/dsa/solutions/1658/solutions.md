# 1658. Minimum Operations to Reduce X to Zero: solutions

[LeetCode 1658](https://leetcode.com/problems/minimum-operations-to-reduce-x-to-zero/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every count i of left removals and j of right removals (`i + j ≤ n`), using prefix and suffix sums.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def minOperations(self, nums: List[int], x: int) -> int:
        n = len(nums)
        pre = [0]
        for v in nums:
            pre.append(pre[-1] + v)
        best = n + 1
        for i in range(n + 1):
            for j in range(n - i + 1):
                removed = pre[i] + (pre[n] - pre[n - j])
                if removed == x:
                    best = min(best, i + j)
        return -1 if best == n + 1 else best
```

## Approach 1: Longest middle window with sum total − x
**Idea.** The kept elements form one contiguous middle part summing to `total − x`; find the longest such window with a shrinking sliding window (values are positive). Taught on Day 5.

**Why it works.** Removing i from the left and j from the right keeps `nums[i .. n − j − 1]`, whose sum is `total − x` exactly when the removed sum is x; fewer removals means a longer kept window. With positive values, after shrinking while the sum exceeds the target, `[l, r]` is the only window ending at r that can hit the target, so each right end is checked in amortised O(1) [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def minOperations(self, nums: List[int], x: int) -> int:
        n = len(nums)
        target = sum(nums) - x
        if target < 0:
            return -1
        if target == 0:
            return n
        l = s = 0
        longest = -1
        for r, v in enumerate(nums):
            s += v
            while s > target:
                s -= nums[l]
                l += 1
            if s == target:
                longest = max(longest, r - l + 1)
        return -1 if longest < 0 else n - longest
```

## Approach 2: Left prefix sums and a map of right suffix sums
**Idea.** Map every suffix sum to the number of elements it uses; for each left prefix sum p, look up `x − p` among suffix sums that do not overlap the prefix. Prefix sums with a hash map are taught on Day 6.

**Why it works.** Every valid removal is a prefix of length i plus a suffix of length j with sums adding to x and `i + j ≤ n`. Positive values make each suffix sum belong to a unique length, so the map gives the j for a needed sum directly; checking `i + j ≤ n` prevents overlap [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. Works without the window argument, so it is the safer choice if you are unsure about monotonicity.

```python
class Solution:
    def minOperations(self, nums: List[int], x: int) -> int:
        n = len(nums)
        suffix_len = {0: 0}
        s = 0
        for j in range(1, n + 1):
            s += nums[n - j]
            suffix_len[s] = j
        best = n + 1
        p = 0
        for i in range(n + 1):
            if i > 0:
                p += nums[i - 1]
            if p > x:
                break
            j = suffix_len.get(x - p)
            if j is not None and i + j <= n:
                best = min(best, i + j)
        return -1 if best == n + 1 else best
```

## Interview choice
Approach 1 [Likely]. The reframing ("remove from both ends" = "keep the longest middle with sum total − x") is the insight the problem tests; say it first, then note that positivity justifies the window.
