# 26. Remove Duplicates from Sorted Array: solutions

[LeetCode 26](https://leetcode.com/problems/remove-duplicates-from-sorted-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker compares (k, nums[:k]).

## Brute force
**Idea.** Collect distinct values, copy them to the front.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def removeDuplicates(self, nums: List[int]) -> int:
        uniq = []
        for x in nums:
            if not uniq or uniq[-1] != x:
                uniq.append(x)
        nums[:len(uniq)] = uniq
        return len(uniq)
```

## Approach 1: Read and write pointers
**Idea.** Write each new value at the next free slot.

**Why it works.** Because nums is sorted, a value is new exactly when it differs from the last value kept; k ≤ i always, so writing at k never destroys an unread value [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def removeDuplicates(self, nums: List[int]) -> int:
        k = 1
        for i in range(1, len(nums)):
            if nums[i] != nums[k - 1]:
                nums[k] = nums[i]
                k += 1
        return k
```

## Interview choice
Approach 1 [Likely].
