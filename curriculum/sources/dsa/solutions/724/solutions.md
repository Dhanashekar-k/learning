# 724. Find Pivot Index: solutions

[LeetCode 724](https://leetcode.com/problems/find-pivot-index/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** At every index, sum both sides from scratch.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def pivotIndex(self, nums: List[int]) -> int:
        n = len(nums)
        for i in range(n):
            left = sum(nums[j] for j in range(i))
            right = sum(nums[j] for j in range(i + 1, n))
            if left == right:
                return i
        return -1
```

## Approach 1: Total and a running left sum
**Idea.** The right side is the total minus the left side minus the pivot, so only the left sum needs tracking. Prefix sums are taught on Day 6.

**Why it works.** Invariant: when index i is tested, `left = sum(nums[:i])`, so `total − left − nums[i] = sum(nums[i + 1:])`. Testing indices left to right returns the leftmost pivot [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def pivotIndex(self, nums: List[int]) -> int:
        total = sum(nums)
        left = 0
        for i, x in enumerate(nums):
            if left == total - left - x:
                return i
            left += x
        return -1
```

## Approach 2: Explicit prefix array
**Idea.** Build `pre` with `pre[0] = 0`; index i is a pivot when `pre[i] == pre[n] − pre[i + 1]`.

**Why it works.** `pre[i]` is the left sum and `pre[n] − pre[i + 1]` the right sum, by the definition of prefix sums [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. The same logic as Approach 1 with memory spent on the array; useful if you also need arbitrary range sums.

```python
class Solution:
    def pivotIndex(self, nums: List[int]) -> int:
        pre = [0]
        for x in nums:
            pre.append(pre[-1] + x)
        n = len(nums)
        for i in range(n):
            if pre[i] == pre[n] - pre[i + 1]:
                return i
        return -1
```

## Interview choice
Approach 1 [Likely]: O(1) memory, and the identity "right = total − left − pivot" is the one-line insight worth saying aloud.
