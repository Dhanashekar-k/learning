# Upper Bound: solutions

[Upper Bound (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/implement-upper-bound/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Linear scan.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def upperBound(self, arr: List[int], target: int) -> int:
        for i, x in enumerate(arr):
            if x > target:
                return i
        return len(arr)
```

## Approach 1: Binary search for the first arr[i] > target
**Idea.** Same template, strict predicate. Taught on Day 10.

**Why it works.** The strict predicate is also monotone in a sorted array [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def upperBound(self, arr: List[int], target: int) -> int:
        lo, hi = 0, len(arr)
        while lo < hi:
            mid = (lo + hi) // 2
            if arr[mid] > target:
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Interview choice
Approach 1, or bisect_right [Likely].
