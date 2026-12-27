# 1695. Maximum Erasure Value: solutions

[LeetCode 1695](https://leetcode.com/problems/maximum-erasure-value/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** From each start, extend while the values stay distinct; track the sum.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def maximumUniqueSubarray(self, nums: List[int]) -> int:
        best = 0
        n = len(nums)
        for i in range(n):
            seen = set()
            s = 0
            for j in range(i, n):
                if nums[j] in seen:
                    break
                seen.add(nums[j])
                s += nums[j]
                best = max(best, s)
        return best
```

## Approach 1: Sliding window with a set and a running sum
**Idea.** Keep a window of distinct values; on a duplicate, shrink from the left until the earlier copy has left. Taught on Day 5.

**Why it works.** Invariant: the set holds exactly the values of `nums[l..r − 1]`, all distinct, and `s` is their sum. Shrinking until `nums[r]` is absent gives the longest distinct window ending at r; with positive values it also has the largest sum among them [Certain].

**Complexity.** Time O(n): each element enters and leaves once. Space O(n) [Certain].

```python
class Solution:
    def maximumUniqueSubarray(self, nums: List[int]) -> int:
        seen = set()
        l = s = best = 0
        for x in nums:
            while x in seen:
                seen.remove(nums[l])
                s -= nums[l]
                l += 1
            seen.add(x)
            s += x
            best = max(best, s)
        return best
```

## Approach 2: Last index plus prefix sums, jump the left edge
**Idea.** Store each value's last index and jump `l` past it on a repeat; compute window sums from a prefix array. Prefix sums are taught on Day 6.

**Why it works.** Invariant: `nums[l..r]` has no repeats; `l = max(l, last[x] + 1)` excludes the earlier copy without moving the edge backwards, and `pre[r + 1] − pre[l]` is the window's sum [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. No inner loop; the array `last` can be a list of size 10^4 + 1 because values are bounded.

```python
class Solution:
    def maximumUniqueSubarray(self, nums: List[int]) -> int:
        last = {}
        pre = [0]
        for x in nums:
            pre.append(pre[-1] + x)
        l = best = 0
        for r, x in enumerate(nums):
            if x in last and last[x] >= l:
                l = last[x] + 1
            last[x] = r
            best = max(best, pre[r + 1] - pre[l])
        return best
```

## Interview choice
Approach 1 [Likely]: it is the Longest Substring template with a sum. Mention that positivity is what makes "longest distinct window" and "largest-sum distinct window" the same thing; with negative values you would need more care.
