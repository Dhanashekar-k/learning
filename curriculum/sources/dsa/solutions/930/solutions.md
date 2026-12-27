# 930. Binary Subarrays With Sum: solutions

[LeetCode 930](https://leetcode.com/problems/binary-subarrays-with-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each start, extend with a running sum and count matches.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def numSubarraysWithSum(self, nums: List[int], goal: int) -> int:
        n = len(nums)
        total = 0
        for i in range(n):
            s = 0
            for j in range(i, n):
                s += nums[j]
                if s == goal:
                    total += 1
                elif s > goal:
                    break
        return total
```

## Approach 1: Prefix sums with a count map
**Idea.** Count earlier prefix sums equal to `prefix − goal`. Taught on Day 6.

**Why it works.** Subarray `i..j` has sum `pre[j + 1] − pre[i]`; for each end, the matching starts are exactly the earlier prefixes with value `pre[j + 1] − goal`, and `{0: 1}` stands for the empty prefix so subarrays starting at index 0 count [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. Prefix sums of a 0/1 array lie in [0, n], so a list of n + 1 counts can replace the dict.

```python
class Solution:
    def numSubarraysWithSum(self, nums: List[int], goal: int) -> int:
        count = [0] * (len(nums) + 2)
        count[0] = 1
        prefix = total = 0
        for x in nums:
            prefix += x
            if prefix >= goal:
                total += count[prefix - goal]
            count[prefix] += 1
        return total
```

## Approach 2: At most goal minus at most goal − 1
**Idea.** "At most g" is monotone, so a shrinking window counts subarrays with sum ≤ g (each right end adds the window length). Exactly goal = atMost(goal) − atMost(goal − 1). Windows are taught on Day 5.

**Why it works.** For non-negative values, the valid left edges for "sum ≤ g" at a fixed right end form a contiguous range ending at the right end, of length `r − l + 1` after shrinking; subtracting the counts for g − 1 leaves exactly the subarrays with sum g [Certain].

**Complexity.** Time O(n), space O(1) [Certain]. The general trick for "exactly k" counts with non-negative values (also LeetCode 992 and 1248).

```python
class Solution:
    def numSubarraysWithSum(self, nums: List[int], goal: int) -> int:
        def at_most(g):
            if g < 0:
                return 0
            l = s = res = 0
            for r, x in enumerate(nums):
                s += x
                while s > g:
                    s -= nums[l]
                    l += 1
                res += r - l + 1
            return res

        return at_most(goal) - at_most(goal - 1)
```

## Approach 3: Gaps between ones
**Idea.** Record the positions of the ones. For goal ≥ 1, a subarray with exactly goal ones is fixed by its first and last one; the number of such subarrays is (zeros before the first one + 1) × (zeros after the last one + 1). For goal = 0, each run of z zeros contributes z(z + 1)/2.

**Why it works.** Every subarray with exactly goal ones contains a unique block of goal consecutive ones (by position in the list of ones) and extends left and right only into the zeros next to that block [Certain].

**Complexity.** Time O(n), space O(number of ones) [Certain].

```python
class Solution:
    def numSubarraysWithSum(self, nums: List[int], goal: int) -> int:
        ones = [-1] + [i for i, x in enumerate(nums) if x] + [len(nums)]
        if goal == 0:
            return sum((ones[i + 1] - ones[i] - 1) * (ones[i + 1] - ones[i]) // 2 for i in range(len(ones) - 1))
        total = 0
        for i in range(1, len(ones) - goal):
            left = ones[i] - ones[i - 1]
            right = ones[i + goal] - ones[i + goal - 1]
            total += left * right
        return total
```

## Interview choice
Approach 1 [Likely]: it is the Subarray Sum Equals K template and works whatever the values. Mention Approach 2 as the window version for non-negative arrays, and explain why a single window for "exactly" fails (zeros keep the sum unchanged).
