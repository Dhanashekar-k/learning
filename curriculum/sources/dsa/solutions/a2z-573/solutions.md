# Heapify Algorithm: solutions

[Heapify Algorithm (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/heapify-algorithm?category=theory-and-implementation&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

Any valid min-heap with the updated multiset is accepted; the checker validates heap order and contents.

## Brute force
**Idea.** Assign, then sort.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def heapify(self, nums: List[int], ind: int, val: int) -> None:
        nums[ind] = val
        nums.sort()
```

## Approach 1: Sift up or sift down
**Idea.** Repair along one path. Taught on Day 18.

**Why it works.** A decrease can only break the relation with ancestors, which sift up repairs; an increase can only break relations with descendants, which sift down repairs by swapping with the smaller child [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def heapify(self, nums: List[int], ind: int, val: int) -> None:
        old, nums[ind] = nums[ind], val
        i, n = ind, len(nums)
        if val < old:
            while i > 0 and nums[(i - 1) // 2] > nums[i]:
                p = (i - 1) // 2
                nums[i], nums[p] = nums[p], nums[i]
                i = p
        else:
            while True:
                s = i
                for c in (2 * i + 1, 2 * i + 2):
                    if c < n and nums[c] < nums[s]:
                        s = c
                if s == i:
                    break
                nums[i], nums[s] = nums[s], nums[i]
                i = s
```

## Interview choice
Approach 1 [Likely].
