# Convert Min Heap to Max Heap: solutions

[Convert Min Heap to Max Heap (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/convert-min-heap-to-max-heap?category=theory-and-implementation&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

Any valid max-heap with the same values is accepted.

## Brute force
**Idea.** Sort descending.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def minToMaxHeap(self, nums: List[int]) -> None:
        nums.sort(reverse=True)
```

## Approach 1: Bottom-up max-heapify
**Idea.** Same as building a heap, with the comparison flipped. Taught on Day 18.

**Why it works.** Sifting down each internal node after its subtrees are max-heaps makes its subtree a max-heap; total work is O(n) [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def minToMaxHeap(self, nums: List[int]) -> None:
        n = len(nums)
        for start in range(n // 2 - 1, -1, -1):
            i = start
            while True:
                b = i
                for c in (2 * i + 1, 2 * i + 2):
                    if c < n and nums[c] > nums[b]:
                        b = c
                if b == i:
                    break
                nums[i], nums[b] = nums[b], nums[i]
                i = b
```

## Interview choice
Approach 1 [Likely].
