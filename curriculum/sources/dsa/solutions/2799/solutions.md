# 2799. Count Complete Subarrays in an Array: solutions

[LeetCode 2799](https://leetcode.com/problems/count-complete-subarrays-in-an-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every start, extended with a set.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def countCompleteSubarrays(self, nums: List[int]) -> int:
        k = len(set(nums))
        total = 0
        for i in range(len(nums)):
            seen = set()
            for j in range(i, len(nums)):
                seen.add(nums[j])
                if len(seen) == k:
                    total += 1
        return total
```

## Approach 1: Sliding window counting valid starts
**Idea.** Keep the latest start that still leaves the window complete. Sliding windows are taught on Day 5.

**Why it works.** For a fixed end hi, the set of complete starts is 0..L(hi) for some L(hi) (shorter windows lose values); L(hi) never decreases as hi grows. The loop moves lo to L(hi) by dropping nums[lo] only while it still occurs later in the window, so lo + 1 counts the complete starts [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import defaultdict

class Solution:
    def countCompleteSubarrays(self, nums: List[int]) -> int:
        k = len(set(nums))
        cnt = defaultdict(int)
        distinct = lo = total = 0
        for x in nums:
            if cnt[x] == 0:
                distinct += 1
            cnt[x] += 1
            while distinct == k and cnt[nums[lo]] > 1:
                cnt[nums[lo]] -= 1
                lo += 1
            if distinct == k:
                total += lo + 1
        return total
```

## Approach 2: At most k distinct minus at most k − 1 distinct
**Idea.** Count subarrays with at most d distinct values for d = k and d = k − 1; the difference is the number with exactly k, which equals the complete ones.

**Why it works.** No subarray has more than k distinct values, so "exactly k" is "at most k" minus "at most k − 1"; the at-most count uses the standard shrinking window, adding the window length for each end [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import defaultdict

class Solution:
    def countCompleteSubarrays(self, nums: List[int]) -> int:
        def at_most(d):
            cnt = defaultdict(int)
            distinct = lo = total = 0
            for hi, x in enumerate(nums):
                if cnt[x] == 0:
                    distinct += 1
                cnt[x] += 1
                while distinct > d:
                    cnt[nums[lo]] -= 1
                    if cnt[nums[lo]] == 0:
                        distinct -= 1
                    lo += 1
                total += hi - lo + 1
            return total

        k = len(set(nums))
        return at_most(k) - at_most(k - 1)
```

## Interview choice
Approach 1 [Likely]; Approach 2 is the reusable pattern for "exactly k distinct".
