# Check if an array represents a min heap: solutions

[Check if an array represents a min heap (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/check-if-an-array-represents-a-min-heap-?category=theory-and-implementation&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Every ancestor pair.

**Complexity.** Time O(n log n), space O(1) [Certain].

```python
class Solution:
    def isHeap(self, nums: List[int]) -> bool:
        for j in range(1, len(nums)):
            i = j
            while i > 0:
                i = (i - 1) // 2
                if nums[i] > nums[j]:
                    return False
        return True
```

## Approach 1: Parent-child checks
**Idea.** Check each internal node once. Taught on Day 18.

**Why it works.** Heap order along every path follows from the parent-child relations by transitivity [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def isHeap(self, nums: List[int]) -> bool:
        n = len(nums)
        for i in range(n // 2):
            for c in (2 * i + 1, 2 * i + 2):
                if c < n and nums[i] > nums[c]:
                    return False
        return True
```

## Interview choice
Approach 1 [Likely].
