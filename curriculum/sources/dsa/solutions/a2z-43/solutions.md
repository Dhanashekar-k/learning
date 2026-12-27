# Second Largest Element: solutions

[Second Largest Element (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/second-largest3735/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Distinct values sorted.

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def getSecondLargest(self, arr: List[int]) -> int:
        vals = sorted(set(arr))
        return vals[-2] if len(vals) >= 2 else -1
```

## Approach 1: Track the top two distinct values
**Idea.** One pass with first and second.

**Why it works.** Invariant: first and second are the largest and second-largest distinct values of the prefix (−1 when missing). Each case keeps it: a new maximum demotes first, a value strictly between replaces second, duplicates of first are ignored [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def getSecondLargest(self, arr: List[int]) -> int:
        first = second = -1
        for x in arr:
            if x > first:
                first, second = x, first
            elif first > x > second:
                second = x
        return second
```

## Interview choice
Approach 1 [Likely]; say how duplicates of the maximum are handled.
