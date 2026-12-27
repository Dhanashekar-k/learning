# Longest subarray with sum K: solutions

[Longest subarray with sum K (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/longest-sub-array-with-sum-k0809/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Extend every start.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def longestSubarray(self, arr: List[int], k: int) -> int:
        best = 0
        for i in range(len(arr)):
            s = 0
            for j in range(i, len(arr)):
                s += arr[j]
                if s == k:
                    best = max(best, j - i + 1)
        return best
```

## Approach 1: Prefix sums with first occurrences
**Idea.** A dict from prefix sum to its first index. Taught on Day 6.

**Why it works.** arr[i..j − 1] sums to k exactly when P[i] = P[j] − k; for a fixed j the longest such subarray uses the smallest i, which first[] stores [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def longestSubarray(self, arr: List[int], k: int) -> int:
        first = {0: 0}
        P = best = 0
        for j, x in enumerate(arr, 1):
            P += x
            i = first.get(P - k)
            if i is not None and j - i > best:
                best = j - i
            if P not in first:
                first[P] = j
        return best
```

## Interview choice
Approach 1 [Likely]; ask whether values can be negative before reaching for a window.
