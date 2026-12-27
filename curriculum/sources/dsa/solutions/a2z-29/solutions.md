# Kadane's Algorithm: solutions

[Kadane's Algorithm (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/kadanes-algorithm-1587115620/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Extend every start.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def maxSubarraySum(self, arr: List[int]) -> int:
        best = arr[0]
        for i in range(len(arr)):
            s = 0
            for j in range(i, len(arr)):
                s += arr[j]
                best = max(best, s)
        return best
```

## Approach 1: Prefix sum minus smallest earlier prefix
**Idea.** The Day 6 view of the problem.

**Why it works.** Every non-empty subarray ending at j has sum P[j] − P[i] for some i < j + 1 (prefix positions), maximised by the smallest earlier prefix [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxSubarraySum(self, arr: List[int]) -> int:
        P = low = 0
        best = float("-inf")
        for x in arr:
            P += x
            best = max(best, P - low)
            low = min(low, P)
        return best
```

## Approach 2: Kadane's running sum
**Idea.** Best sum ending here = max(x, best ending at the previous index + x). Taught on Day 30.

**Why it works.** A best subarray ending at j either is arr[j] alone or extends a best subarray ending at j − 1 [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxSubarraySum(self, arr: List[int]) -> int:
        cur = best = arr[0]
        for x in arr[1:]:
            cur = max(x, cur + x)
            best = max(best, cur)
        return best
```

## Interview choice
Approach 2 is the standard answer; Approach 1 shows why it works [Likely].
