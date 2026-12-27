# Ninja's training: solutions

[Geek's Training (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/geeks-training/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** All valid sequences.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def maximumPoints(self, arr: List[List[int]]) -> int:
        def go(i, last):
            if i == len(arr):
                return 0
            return max(arr[i][a] + go(i + 1, a) for a in range(3) if a != last)
        return go(0, -1)
```

## Approach 1: DP over (day, last activity)
**Idea.** Three running values. Taught on Day 29.

**Why it works.** An optimal plan ending with activity a on day i is a plan for days 0..i − 1 ending with some b ≠ a, which must itself be optimal [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maximumPoints(self, arr: List[List[int]]) -> int:
        a, b, c = arr[0]
        for x, y, z in arr[1:]:
            a, b, c = x + max(b, c), y + max(a, c), z + max(a, b)
        return max(a, b, c)
```

## Interview choice
Approach 1 [Likely].
