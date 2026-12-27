# Merge Sorting: solutions

[Merge Sorting (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/merge-sort/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker returns arr after the call.

## Brute force
**Idea.** Repeatedly extract the minimum into a new list.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def mergeSort(self, arr: List[int]) -> None:
        rest, out = arr[:], []
        while rest:
            m = min(rest)
            rest.remove(m)
            out.append(m)
        arr[:] = out
```

## Approach 1: Top-down merge sort
**Idea.** Sort both halves recursively, then merge. Merge sort is taught on Day 13.

**Why it works.** By induction both halves are sorted; merging two sorted lists by repeatedly taking the smaller head produces their sorted union; the recursion depth is log n and each level does O(n) work [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def mergeSort(self, arr: List[int]) -> None:
        def sort(a):
            if len(a) <= 1:
                return a
            mid = len(a) // 2
            left, right = sort(a[:mid]), sort(a[mid:])
            out, i, j = [], 0, 0
            while i < len(left) and j < len(right):
                if left[i] <= right[j]:
                    out.append(left[i])
                    i += 1
                else:
                    out.append(right[j])
                    j += 1
            out.extend(left[i:])
            out.extend(right[j:])
            return out
        arr[:] = sort(arr)
```

## Interview choice
Approach 1 [Likely]; state the invariant and the complexity.
