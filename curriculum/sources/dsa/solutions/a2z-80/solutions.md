# Lower Bound: solutions

[Lower Bound (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/implement-lower-bound/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Linear scan.

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def lowerBound(self, arr: List[int], target: int) -> int:
        for i, x in enumerate(arr):
            if x >= target:
                return i
        return len(arr)
```

## Approach 1: Binary search on a half-open range
**Idea.** First index where arr[i] ≥ target. Taught on Day 10.

**Why it works.** The predicate is monotone in a sorted array; the loop keeps the first true index in [lo, hi] with hi = n meaning 'none' [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def lowerBound(self, arr: List[int], target: int) -> int:
        lo, hi = 0, len(arr)
        while lo < hi:
            mid = (lo + hi) // 2
            if arr[mid] >= target:
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Interview choice
Approach 1, or bisect_left [Likely].
