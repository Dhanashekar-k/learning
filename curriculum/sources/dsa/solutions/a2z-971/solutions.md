# Sum of Subarray Minimums: solutions

[Sum of Subarray Minimums (LeetCode 907, Striver A2Z item)](https://leetcode.com/problems/sum-of-subarray-minimums/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Extend each start keeping the minimum.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def sumSubarrayMins(self, arr: List[int]) -> int:
        total = 0
        for i in range(len(arr)):
            m = arr[i]
            for j in range(i, len(arr)):
                m = min(m, arr[j])
                total += m
        return total % (10 ** 9 + 7)
```

## Approach 1: Monotonic stack contribution counting
**Idea.** Count subarrays owned by each element. Taught on Day 9.

**Why it works.** With the stack kept strictly increasing (pop while top ≥ current), the index j that pops i is the first later index with arr[j] ≤ arr[i], and the element left under i is the last earlier index with a value < arr[i]. So left · right counts exactly the subarrays whose rightmost minimum is i, and every subarray has one rightmost minimum [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def sumSubarrayMins(self, arr: List[int]) -> int:
        n, total, st = len(arr), 0, []
        for j in range(n + 1):
            while st and (j == n or arr[st[-1]] >= arr[j]):
                i = st.pop()
                left = i - (st[-1] if st else -1)
                total += arr[i] * left * (j - i)
            st.append(j)
        return total % (10 ** 9 + 7)
```

## Interview choice
Approach 1 [Likely]; state the tie rule explicitly.
