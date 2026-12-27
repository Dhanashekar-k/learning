# Reverse an array: solutions

[Reverse an array (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/reverse-an-array/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The checker returns the list after the call, so expected values show the reversed array.

## Brute force
**Idea.** Reversed copy written back.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def reverseArray(self, arr: List[int]) -> None:
        rev = [arr[len(arr) - 1 - i] for i in range(len(arr))]
        for i, x in enumerate(rev):
            arr[i] = x
```

## Approach 1: Two-index swap
**Idea.** Swap the ends and move inward.

**Why it works.** Each swap puts two elements in their final positions, and the loop stops when the unfinished middle is empty or one element [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def reverseArray(self, arr: List[int]) -> None:
        i, j = 0, len(arr) - 1
        while i < j:
            arr[i], arr[j] = arr[j], arr[i]
            i += 1
            j -= 1
```

## Interview choice
Approach 1, or `arr.reverse()` [Likely].
