# Reverse an array 2: solutions

[Reverse an array II (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/reverse-an-array-ii?category=basic-recursion&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Recursion on slices.

**Complexity.** Time O(n^2), space O(n^2) total [Certain].

```python
class Solution:
    def reverseArray(self, nums: List[int]) -> List[int]:
        return [] if not nums else self.reverseArray(nums[1:]) + [nums[0]]
```

## Approach 1: Index mapping
**Idea.** Fill each position from its mirror.

**Why it works.** Position i of the reversal holds the element n − 1 − i places from the start [Certain].

**Complexity.** Time O(n), space O(n) for the output [Certain].

```python
class Solution:
    def reverseArray(self, nums: List[int]) -> List[int]:
        n = len(nums)
        return [nums[n - 1 - i] for i in range(n)]
```

## Interview choice
Approach 1, or nums[::-1] [Likely].
