# Check if the Array is Sorted II: solutions

[Check if Array Is Sorted and Rotated (LeetCode 1752, Striver A2Z item)](https://leetcode.com/problems/check-if-array-is-sorted-and-rotated/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every rotation.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def check(self, nums: List[int]) -> bool:
        n = len(nums)
        for k in range(n):
            r = nums[k:] + nums[:k]
            if all(r[i] <= r[i + 1] for i in range(n - 1)):
                return True
        return False
```

## Approach 1: Count circular descents
**Idea.** At most one place where the order drops.

**Why it works.** A sorted array read circularly drops only at the wrap from the maximum back to the minimum (or not at all if all equal); rotation does not change the circular sequence, and conversely one drop lets you rotate the array to start just after it [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def check(self, nums: List[int]) -> bool:
        n = len(nums)
        return sum(nums[i] > nums[(i + 1) % n] for i in range(n)) <= 1
```

## Interview choice
Approach 1 [Likely].
