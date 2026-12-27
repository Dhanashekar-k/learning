# 2461. Maximum Sum of Distinct Subarrays With Length K: solutions

[LeetCode 2461](https://leetcode.com/problems/maximum-sum-of-distinct-subarrays-with-length-k/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For every window of length k, check distinctness with a set and sum it.

**Complexity.** Time O(n·k), space O(k) [Certain].

```python
class Solution:
    def maximumSubarraySum(self, nums: List[int], k: int) -> int:
        best = 0
        for i in range(len(nums) - k + 1):
            w = nums[i:i + k]
            if len(set(w)) == k:
                best = max(best, sum(w))
        return best
```

## Approach 1: Fixed window with a count map
**Idea.** Slide a window of length k, maintaining counts, the number of distinct keys and the sum. Taught on Day 5.

**Why it works.** Invariant: after step i (once i ≥ k − 1), `cnt` holds exactly the counts of `nums[i − k + 1 .. i]` with no zero entries, and `s` is their sum. The window is all-distinct exactly when it has k keys [Certain].

**Complexity.** Time O(n), space O(k) [Certain].

```python
class Solution:
    def maximumSubarraySum(self, nums: List[int], k: int) -> int:
        cnt = {}
        s = best = 0
        for i, x in enumerate(nums):
            cnt[x] = cnt.get(x, 0) + 1
            s += x
            if i >= k:
                y = nums[i - k]
                cnt[y] -= 1
                if cnt[y] == 0:
                    del cnt[y]
                s -= y
            if i >= k - 1 and len(cnt) == k:
                best = max(best, s)
        return best
```

## Approach 2: Distinct-window left edge plus prefix sums
**Idea.** Track the left edge of the longest all-distinct window ending at i (jump past the last copy of `nums[i]`, as in Longest Substring Without Repeating Characters). If that window has length at least k, the last k elements are distinct; their sum comes from a prefix array. Prefix sums are taught on Day 6.

**Why it works.** The k elements ending at i are distinct exactly when the longest distinct window ending at i has length ≥ k; `l = max(l, last[x] + 1)` maintains that window's left edge [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. Handy when you need the answer for several k at once.

```python
class Solution:
    def maximumSubarraySum(self, nums: List[int], k: int) -> int:
        pre = [0]
        for x in nums:
            pre.append(pre[-1] + x)
        last = {}
        l = best = 0
        for i, x in enumerate(nums):
            if x in last and last[x] >= l:
                l = last[x] + 1
            last[x] = i
            if i - l + 1 >= k:
                best = max(best, pre[i + 1] - pre[i + 1 - k])
        return best
```

## Interview choice
Approach 1 [Likely]. The detail worth saying is "delete keys when their count reaches zero, so `len(cnt)` is the distinct count".
