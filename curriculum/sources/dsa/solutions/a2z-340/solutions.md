# Check if the Array is Sorted I: solutions

[Check if the Array is Sorted I (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/check-if-an-array-is-sorted0701/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Compare with a sorted copy.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def arraySortedOrNot(self, arr: List[int]) -> bool:
        return arr == sorted(arr)
```

## Approach 1: Adjacent comparisons
**Idea.** Look for a descent.

**Why it works.** ≤ is transitive, so if every adjacent pair is ordered then every pair is; one descent is a witness of disorder [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def arraySortedOrNot(self, arr: List[int]) -> bool:
        for i in range(1, len(arr)):
            if arr[i - 1] > arr[i]:
                return False
        return True
```

## Interview choice
Approach 1 [Likely].
