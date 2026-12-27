# Left Rotate Array by One: solutions

[Left Rotate Array by One (Striver A2Z item; links to LeetCode 189)](https://leetcode.com/problems/rotate-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker returns the list after the call.

## Brute force
**Idea.** Rotated copy written back.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def rotateLeftByOne(self, nums: List[int]) -> None:
        nums[:] = nums[1:] + nums[:1]
```

## Approach 1: Save the first element and shift
**Idea.** One saved value and a left shift.

**Why it works.** Copying left to right reads nums[i] before slot i is overwritten, and the saved first element fills the freed last slot [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def rotateLeftByOne(self, nums: List[int]) -> None:
        first = nums[0]
        for i in range(1, len(nums)):
            nums[i - 1] = nums[i]
        nums[-1] = first
```

## Interview choice
Approach 1 [Likely].
