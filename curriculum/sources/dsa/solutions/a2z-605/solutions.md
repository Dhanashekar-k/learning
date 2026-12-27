# Largest Subarray with Sum 0: solutions

[Largest Subarray with Sum 0 (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/largest-subarray-with-0-sum/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Extend every start.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def maxLen(self, arr: List[int]) -> int:
        best = 0
        for i in range(len(arr)):
            s = 0
            for j in range(i, len(arr)):
                s += arr[j]
                if s == 0:
                    best = max(best, j - i + 1)
        return best
```

## Approach 1: Equal prefix sums
**Idea.** First occurrence of each prefix value. Taught on Day 6.

**Why it works.** arr[i..j − 1] sums to 0 exactly when P[i] = P[j]; the earliest i with that prefix value gives the longest subarray ending at j [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def maxLen(self, arr: List[int]) -> int:
        first = {0: 0}
        P = best = 0
        for j, x in enumerate(arr, 1):
            P += x
            if P in first:
                best = max(best, j - first[P])
            else:
                first[P] = j
        return best
```

## Interview choice
Approach 1 [Likely].
