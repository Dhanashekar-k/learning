# Next Permutation: solutions

[Next Permutation (LeetCode 31, Striver A2Z item)](https://leetcode.com/problems/next-permutation/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker returns nums after the call.

## Brute force
**Idea.** All distinct permutations in order; take the next.

**Complexity.** Time O(n! · n), space O(n! · n) [Certain].

```python
from itertools import permutations

class Solution:
    def nextPermutation(self, nums: List[int]) -> None:
        perms = sorted(set(permutations(nums)))
        k = perms.index(tuple(nums))
        nums[:] = perms[(k + 1) % len(perms)]
```

## Approach 1: Pivot, swap, reverse suffix
**Idea.** The classic in-place step.

**Why it works.** The suffix after i is non-increasing, so it is already the largest arrangement of its values; the next permutation must increase position i by the smallest possible amount (the rightmost larger value in the suffix) and then make the suffix as small as possible, which reversing the still non-increasing suffix does [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def nextPermutation(self, nums: List[int]) -> None:
        n = len(nums)
        i = n - 2
        while i >= 0 and nums[i] >= nums[i + 1]:
            i -= 1
        if i >= 0:
            j = n - 1
            while nums[j] <= nums[i]:
                j -= 1
            nums[i], nums[j] = nums[j], nums[i]
        lo, hi = i + 1, n - 1
        while lo < hi:
            nums[lo], nums[hi] = nums[hi], nums[lo]
            lo += 1
            hi -= 1
```

## Interview choice
Approach 1 [Likely]; derive it on [1, 3, 2] first.
