# Union of two sorted arrays: solutions

[Union of two sorted arrays (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/union-of-two-sorted-arrays-1587115621/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Set union, then sort.

**Complexity.** Time O((n + m) log(n + m)), space O(n + m) [Certain].

```python
class Solution:
    def findUnion(self, a: List[int], b: List[int]) -> List[int]:
        return sorted(set(a) | set(b))
```

## Approach 1: Two-pointer merge with dedup
**Idea.** Merge like merge sort, skipping repeats.

**Why it works.** The merge emits values in non-decreasing order; equal values are adjacent in that order, so comparing with the last emitted value removes every duplicate [Certain].

**Complexity.** Time O(n + m), space O(n + m) for the output [Certain].

```python
class Solution:
    def findUnion(self, a: List[int], b: List[int]) -> List[int]:
        out = []
        i = j = 0
        while i < len(a) or j < len(b):
            if j == len(b) or (i < len(a) and a[i] <= b[j]):
                x = a[i]
                i += 1
            else:
                x = b[j]
                j += 1
            if not out or out[-1] != x:
                out.append(x)
        return out
```

## Interview choice
Approach 1 [Likely].
