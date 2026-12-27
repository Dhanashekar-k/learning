# Heap Sort: solutions

[Heap Sort (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/heap-sort/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker returns arr after the call.

## Brute force
**Idea.** Selection sort.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def heapSort(self, arr: List[int]) -> None:
        n = len(arr)
        for i in range(n - 1):
            m = min(range(i, n), key=arr.__getitem__)
            arr[i], arr[m] = arr[m], arr[i]
```

## Approach 1: Max-heap then repeated extraction
**Idea.** Heap over the unsorted prefix. Taught on Day 18.

**Why it works.** The heap root is the largest unsorted value; moving it to the end of the prefix extends the sorted suffix, and one sift down restores the heap [Certain].

**Complexity.** Time O(n log n), space O(1) [Certain].

```python
class Solution:
    def heapSort(self, arr: List[int]) -> None:
        def sift(i, n):
            while True:
                b = i
                for c in (2 * i + 1, 2 * i + 2):
                    if c < n and arr[c] > arr[b]:
                        b = c
                if b == i:
                    return
                arr[i], arr[b] = arr[b], arr[i]
                i = b

        n = len(arr)
        for i in range(n // 2 - 1, -1, -1):
            sift(i, n)
        for end in range(n - 1, 0, -1):
            arr[0], arr[end] = arr[end], arr[0]
            sift(0, end)
```

## Interview choice
Approach 1 [Likely].
