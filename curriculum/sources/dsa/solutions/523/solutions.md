# 523. Continuous Subarray Sum: solutions

[LeetCode 523](https://leetcode.com/problems/continuous-subarray-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For every start, extend with a running sum and test divisibility from length 2 on.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def checkSubarraySum(self, nums: List[int], k: int) -> bool:
        n = len(nums)
        for i in range(n):
            s = nums[i]
            for j in range(i + 1, n):
                s += nums[j]
                if s % k == 0:
                    return True
        return False
```

## Approach 1: Prefix remainders with first positions
**Idea.** Two prefixes with the same remainder modulo k bound a subarray whose sum is a multiple of k; keep the first index of each remainder and require a gap of at least 2. Prefix sums are taught on Day 6.

**Why it works.** `pre[i + 1] − pre[j + 1] ≡ 0 (mod k)` exactly when the remainders match. Keeping the earliest index maximises the gap for each remainder, so if any valid subarray ends at i, the earliest matching prefix gives length at least 2 as well. `{0: -1}` represents the empty prefix [Certain].

**Complexity.** Time O(n), space O(min(n, k)) [Certain].

```python
class Solution:
    def checkSubarraySum(self, nums: List[int], k: int) -> bool:
        first = {0: -1}
        r = 0
        for i, x in enumerate(nums):
            r = (r + x) % k
            if r in first:
                if i - first[r] >= 2:
                    return True
            else:
                first[r] = i
        return False
```

## Interview choice
Approach 1 [Likely]. Say the two details: the map starts with `{0: -1}`, and it keeps the first index (insert only if absent), because that maximises the length.
