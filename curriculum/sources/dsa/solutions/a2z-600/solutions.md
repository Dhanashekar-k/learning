# Kth Missing Positive Number: solutions

[Kth Missing Positive Number (LeetCode 1539, Striver A2Z item)](https://leetcode.com/problems/kth-missing-positive-number/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Walk the integers.

**Complexity.** Time O(n + k), space O(n) [Certain].

```python
class Solution:
    def findKthPositive(self, arr: List[int], k: int) -> int:
        have, x = set(arr), 0
        while k:
            x += 1
            if x not in have:
                k -= 1
        return x
```

## Approach 1: Binary search on the missing count
**Idea.** missing(i) = arr[i] − (i + 1). Taught on Day 11.

**Why it works.** Before arr[i] there are arr[i] − 1 positives, i of which are in arr, so missing(i) counts the gaps; it is non-decreasing. If lo is the first index with missing(lo) ≥ k, the answer lies between arr[lo − 1] and arr[lo] (or after the end) and equals k plus the lo array elements below it [Certain].

**Complexity.** Time O(log n), space O(1) [Certain].

```python
class Solution:
    def findKthPositive(self, arr: List[int], k: int) -> int:
        lo, hi = 0, len(arr)
        while lo < hi:
            mid = (lo + hi) // 2
            if arr[mid] - (mid + 1) >= k:
                hi = mid
            else:
                lo = mid + 1
        return lo + k
```

## Interview choice
Approach 1 [Likely].
