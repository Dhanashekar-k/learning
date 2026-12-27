# Sum of Array Elements: solutions

[Sum of Array Elements (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/sum-all-array-elements/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Recursion on slices.

**Complexity.** Time O(n^2), space O(n^2) [Certain].

```python
class Solution:
    def arraySum(self, arr: List[int]) -> int:
        if not arr:
            return 0
        return arr[0] + self.arraySum(arr[1:])
```

## Approach 1: One running total
**Idea.** A single loop (or the built-in `sum`).

**Why it works.** After reading k elements total is their sum, by induction [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def arraySum(self, arr: List[int]) -> int:
        total = 0
        for x in arr:
            total += x
        return total
```

## Interview choice
Approach 1, or `sum(arr)` [Likely].
