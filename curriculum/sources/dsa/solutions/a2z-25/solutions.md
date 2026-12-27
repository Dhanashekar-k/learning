# Merge two sorted arrays without extra space: solutions

[Merge two sorted arrays (LeetCode 88, Striver A2Z item)](https://leetcode.com/problems/merge-sorted-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker returns nums1 after the call.

## Brute force
**Idea.** Copy and sort.

**Complexity.** Time O((m + n) log(m + n)), space O(1) extra (sort's own buffer aside) [Certain].

```python
class Solution:
    def merge(self, nums1: List[int], m: int, nums2: List[int], n: int) -> None:
        nums1[m:] = nums2
        nums1.sort()
```

## Approach 1: Fill from the back
**Idea.** Three pointers writing the largest remaining value at the end.

**Why it works.** At each step the larger tail value is the largest unplaced value, so it belongs at slot k; k ≥ i always holds, so no unread nums1 value is overwritten [Certain].

**Complexity.** Time O(m + n), space O(1) [Certain].

```python
class Solution:
    def merge(self, nums1: List[int], m: int, nums2: List[int], n: int) -> None:
        i, j, k = m - 1, n - 1, m + n - 1
        while j >= 0:
            if i >= 0 and nums1[i] > nums2[j]:
                nums1[k] = nums1[i]
                i -= 1
            else:
                nums1[k] = nums2[j]
                j -= 1
            k -= 1
```

## Interview choice
Approach 1 [Likely].
