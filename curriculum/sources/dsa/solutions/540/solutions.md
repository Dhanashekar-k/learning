# 540. Single Element in a Sorted Array: solutions

[LeetCode 540](https://leetcode.com/problems/single-element-in-a-sorted-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Check pairs at even indices until one is broken.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def singleNonDuplicate(self, nums: List[int]) -> int:
        for i in range(0, len(nums), 2):
            if i == len(nums) - 1 or nums[i] != nums[i + 1]:
                return nums[i]
        return -1
```

## Approach 1: Binary search over even indices
**Idea.** At an even index, an intact pair means the single element is further right. Taught on Day 10.

**Why it works.** Let s be the single element's index (even, because an even number of elements precede it). For even i < s, `nums[i] == nums[i + 1]`; for even i ≥ s, `nums[i] != nums[i + 1]` (at s the next value differs; after s, pairs start at odd indices). So "pair at even i is broken" is monotone over even indices and first true at s; the loop keeps s in `[lo, hi]` with both even [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def singleNonDuplicate(self, nums: List[int]) -> int:
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if mid % 2:
                mid -= 1
            if nums[mid] == nums[mid + 1]:
                lo = mid + 2
            else:
                hi = mid
        return nums[lo]
```

## Approach 2: Binary search with the XOR-1 partner
**Idea.** For any index i, its partner before the single element is `i ^ 1` (i + 1 for even i, i − 1 for odd i). Search all indices: if `nums[mid] == nums[mid ^ 1]`, the answer is right of mid.

**Why it works.** Left of s, every element equals its `^ 1` partner; at and right of s, none does (pairs have shifted by one). The predicate is monotone over all indices. `mid < hi` holds inside the loop, so `mid ^ 1 ≤ hi` stays in range [Certain].

**Complexity.** Time O(log n), space O(1) [Certain]. Shorter, at the cost of a trick to explain.

```python
class Solution:
    def singleNonDuplicate(self, nums: List[int]) -> int:
        lo, hi = 0, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if nums[mid] == nums[mid ^ 1]:
                lo = mid + 1
            else:
                hi = mid
        return nums[lo]
```

## Approach 3: XOR of everything
**Idea.** Pairs cancel under XOR, leaving the single value. Bit tricks are taught on Day 36.

**Why it works.** XOR is associative and commutative and `x ^ x = 0` [Certain].

**Complexity.** Time O(n), space O(1) [Certain]. Misses the O(log n) requirement and ignores sortedness, but works on unsorted input.

```python
from functools import reduce
from operator import xor

class Solution:
    def singleNonDuplicate(self, nums: List[int]) -> int:
        return reduce(xor, nums)
```

## Interview choice
Approach 1 [Likely]: state the even-index property first. Mention Approach 2 as a compact variant and Approach 3 as the linear baseline.
