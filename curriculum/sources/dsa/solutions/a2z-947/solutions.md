# Selection Sort: solutions

[Selection Sort (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/selection-sort/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker returns arr after the call.

## Brute force
**Idea.** Repeatedly extract the minimum into a new list.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def selectionSort(self, arr: List[int]) -> None:
        rest, out = arr[:], []
        while rest:
            m = min(rest)
            rest.remove(m)
            out.append(m)
        arr[:] = out
```

## Approach 1: In-place selection sort
**Idea.** Swap the minimum of the unsorted suffix into place. Sorting is taught on Day 13.

**Why it works.** After pass i, arr[:i + 1] holds the i + 1 smallest values in order, because each pass places the minimum of the remaining suffix at position i [Certain].

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def selectionSort(self, arr: List[int]) -> None:
        n = len(arr)
        for i in range(n - 1):
            m = i
            for j in range(i + 1, n):
                if arr[j] < arr[m]:
                    m = j
            arr[i], arr[m] = arr[m], arr[i]
```

## Interview choice
Approach 1 [Likely]; state the invariant and the complexity.
