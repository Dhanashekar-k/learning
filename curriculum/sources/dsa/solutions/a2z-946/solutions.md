# Quick Sorting: solutions

[Quick Sorting (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/quick-sort/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker returns arr after the call.

## Brute force
**Idea.** Repeatedly extract the minimum into a new list.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def quickSort(self, arr: List[int]) -> None:
        rest, out = arr[:], []
        while rest:
            m = min(rest)
            rest.remove(m)
            out.append(m)
        arr[:] = out
```

## Approach 1: Randomised quicksort with three-way partition
**Idea.** Pick a random pivot, split into <, =, > in place, recurse on the outer parts. Quickselect and partitioning are taught on Day 15.

**Why it works.** Partition invariant: arr[lo:lt] < p, arr[lt:i] == p, arr[gt + 1:hi + 1] > p; when i passes gt every element is classified, the middle block is final, and recursion sorts the rest. A random pivot gives expected O(n log n) and the equal block prevents quadratic time on many duplicates [Certain].

**Complexity.** Time O(n log n) expected, space O(log n) expected for the explicit stack [Certain].

```python
import random

class Solution:
    def quickSort(self, arr: List[int]) -> None:
        stack = [(0, len(arr) - 1)]
        while stack:
            lo, hi = stack.pop()
            if lo >= hi:
                continue
            p = arr[random.randint(lo, hi)]
            lt, i, gt = lo, lo, hi
            while i <= gt:
                if arr[i] < p:
                    arr[lt], arr[i] = arr[i], arr[lt]
                    lt += 1
                    i += 1
                elif arr[i] > p:
                    arr[i], arr[gt] = arr[gt], arr[i]
                    gt -= 1
                else:
                    i += 1
            stack.append((lo, lt - 1))
            stack.append((gt + 1, hi))
```

## Interview choice
Approach 1 [Likely]; state the invariant and the complexity.
