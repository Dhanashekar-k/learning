# Insertion Sorting: solutions

[Insertion Sorting (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/insertion-sort/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker returns arr after the call.

## Brute force
**Idea.** Repeatedly extract the minimum into a new list.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def insertionSort(self, arr: List[int]) -> None:
        rest, out = arr[:], []
        while rest:
            m = min(rest)
            rest.remove(m)
            out.append(m)
        arr[:] = out
```

## Approach 1: In-place insertion sort
**Idea.** Insert each element into the sorted prefix by shifting larger elements right. Sorting is taught on Day 13.

**Why it works.** Before step i, arr[:i] is sorted; shifting every element greater than x one place right and dropping x into the gap keeps arr[:i + 1] sorted [Certain].

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def insertionSort(self, arr: List[int]) -> None:
        for i in range(1, len(arr)):
            x = arr[i]
            j = i - 1
            while j >= 0 and arr[j] > x:
                arr[j + 1] = arr[j]
                j -= 1
            arr[j + 1] = x
```

## Interview choice
Approach 1 [Likely]; state the invariant and the complexity.
