# Largest Element: solutions

[Largest Element (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/largest-element?category=fundamentals&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Sort a copy.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def largestElement(self, nums: List[int]) -> int:
        return sorted(nums)[-1]
```

## Approach 1: Running maximum
**Idea.** One pass keeping the largest value.

**Why it works.** By induction best is the maximum of the prefix read so far [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def largestElement(self, nums: List[int]) -> int:
        best = nums[0]
        for x in nums:
            if x > best:
                best = x
        return best
```

## Interview choice
Approach 1, or `max(nums)` [Likely].
