# Build heap from a given Array: solutions

[Build heap from a given Array (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/heapify-the-vector--102013/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

Any valid min-heap with the same values is accepted.

## Brute force
**Idea.** Sort ascending.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def buildMinHeap(self, nums: List[int]) -> None:
        nums.sort()
```

## Approach 1: Bottom-up heapify
**Idea.** Sift down every internal node from the last to the root. Taught on Day 18.

**Why it works.** Leaves are trivial heaps; sifting down node i after its children's subtrees are heaps makes i's subtree a heap. The total work is Σ height(i) = O(n) [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def buildMinHeap(self, nums: List[int]) -> None:
        n = len(nums)
        for start in range(n // 2 - 1, -1, -1):
            i = start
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
Approach 1 [Likely]; explain why it is O(n).
