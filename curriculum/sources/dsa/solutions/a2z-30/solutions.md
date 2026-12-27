# Leaders in an Array: solutions

[Leaders in an Array (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/leaders-in-an-array-1587115620/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Check each suffix.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def leaders(self, arr: List[int]) -> List[int]:
        return [x for i, x in enumerate(arr) if all(x >= y for y in arr[i + 1:])]
```

## Approach 1: Suffix maximum from the right
**Idea.** One pass from the right.

**Why it works.** arr[i] is a leader exactly when it is at least the maximum of arr[i + 1:], which best holds when i is visited [Certain].

**Complexity.** Time O(n), space O(n) for the output [Certain].

```python
class Solution:
    def leaders(self, arr: List[int]) -> List[int]:
        out, best = [], float("-inf")
        for x in reversed(arr):
            if x >= best:
                out.append(x)
                best = x
        return out[::-1]
```

## Interview choice
Approach 1 [Likely]; confirm the ≥ versus > rule.
