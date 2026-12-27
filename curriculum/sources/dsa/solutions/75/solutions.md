# 75. Sort Colors: solutions

[LeetCode 75](https://leetcode.com/problems/sort-colors/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Bubble sort: repeatedly swap adjacent elements that are out of order.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def sortColors(self, nums: List[int]) -> None:
        n = len(nums)
        for i in range(n):
            for j in range(n - 1 - i):
                if nums[j] > nums[j + 1]:
                    nums[j], nums[j + 1] = nums[j + 1], nums[j]
```

## Approach 1: Count, then overwrite (two passes)
**Idea.** Count the 0s, 1s and 2s, then write that many of each. Counting is taught on Day 3.

**Why it works.** The sorted list is fully determined by the three counts [Certain].

**Complexity.** Time O(n), space O(1); two passes [Certain].

```python
class Solution:
    def sortColors(self, nums: List[int]) -> None:
        c = [0, 0, 0]
        for x in nums:
            c[x] += 1
        nums[:] = [0] * c[0] + [1] * c[1] + [2] * c[2]
```

## Approach 2: Three-way partition in one pass (Dutch national flag)
**Idea.** Keep three boundaries so the list is 0s | 1s | unread | 2s, and place each read element into its region. Taught on Day 4.

**Why it works.** Invariant: `nums[:lo]` are 0s, `nums[lo:mid]` are 1s, `nums[hi + 1:]` are 2s. Reading a 0 swaps it with the first 1 (or with itself), extending both regions; a 1 extends the 1s; a 2 swaps with the last unread element, which is then still unread, so `mid` stays. Every step shrinks the unread region, so the loop ends with the list sorted [Certain].

**Complexity.** Time O(n), one pass, space O(1) [Certain].

```python
class Solution:
    def sortColors(self, nums: List[int]) -> None:
        lo, mid, hi = 0, 0, len(nums) - 1
        while mid <= hi:
            if nums[mid] == 0:
                nums[lo], nums[mid] = nums[mid], nums[lo]
                lo += 1
                mid += 1
            elif nums[mid] == 1:
                mid += 1
            else:
                nums[mid], nums[hi] = nums[hi], nums[mid]
                hi -= 1
```

## Approach 3: Two partitions (0s forward, then 2s backward)
**Idea.** One pass moves every 0 to the front with a write pointer (as in Move Zeroes); a second pass from the back moves every 2 to the end. Simpler to get right than three pointers.

**Why it works.** After the first pass the prefix `nums[:z]` is all 0s; the second pass partitions the rest into non-2s then 2s, leaving 1s between [Certain].

**Complexity.** Time O(n), two passes, space O(1) [Certain].

```python
class Solution:
    def sortColors(self, nums: List[int]) -> None:
        z = 0
        for i in range(len(nums)):
            if nums[i] == 0:
                nums[z], nums[i] = nums[i], nums[z]
                z += 1
        t = len(nums) - 1
        for i in range(len(nums) - 1, z - 1, -1):
            if nums[i] == 2:
                nums[t], nums[i] = nums[i], nums[t]
                t -= 1
```

## Interview choice
Approach 2 [Likely]: it answers the one-pass follow-up and is the same partition used by quickselect and three-way quicksort (Day 15). State the four regions before coding; the `mid` asymmetry after a swap with `hi` is the classic bug.
