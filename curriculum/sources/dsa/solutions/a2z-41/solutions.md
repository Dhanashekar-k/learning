# Linear Search: solutions

[Linear Search (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/who-will-win-1587115621/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** All matching indices, take the first.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def linearSearch(self, arr: List[int], target: int) -> int:
        hits = [i for i, x in enumerate(arr) if x == target]
        return hits[0] if hits else -1
```

## Approach 1: Early-exit scan
**Idea.** Return at the first match.

**Why it works.** Indices are visited in increasing order, so the first match is the smallest index [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def linearSearch(self, arr: List[int], target: int) -> int:
        for i, x in enumerate(arr):
            if x == target:
                return i
        return -1
```

## Interview choice
Approach 1 [Likely].
