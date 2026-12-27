# Bubble Sort: solutions

[Bubble Sort (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/bubble-sort/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker returns arr after the call.

## Brute force
**Idea.** Repeatedly extract the minimum into a new list.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def bubbleSort(self, arr: List[int]) -> None:
        rest, out = arr[:], []
        while rest:
            m = min(rest)
            rest.remove(m)
            out.append(m)
        arr[:] = out
```

## Approach 1: Bubble sort with early exit
**Idea.** Swap adjacent out-of-order pairs; stop when a pass makes no swap. Sorting is taught on Day 13.

**Why it works.** After pass k, the k largest values occupy the last k positions in order (each pass carries the largest remaining value to the end); a pass with no swap means the array is sorted [Certain].

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def bubbleSort(self, arr: List[int]) -> None:
        n = len(arr)
        for end in range(n - 1, 0, -1):
            swapped = False
            for i in range(end):
                if arr[i] > arr[i + 1]:
                    arr[i], arr[i + 1] = arr[i + 1], arr[i]
                    swapped = True
            if not swapped:
                break
```

## Interview choice
Approach 1 [Likely]; state the invariant and the complexity.
