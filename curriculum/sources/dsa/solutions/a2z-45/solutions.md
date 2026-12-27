# Intersection of two sorted arrays: solutions

[Intersection of two sorted arrays (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/intersection-of-two-sorted-array-1587115620/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Scan b for each distinct value of a.

**Complexity.** Time O(n · m), space O(n) [Certain].

```python
class Solution:
    def intersection(self, a: List[int], b: List[int]) -> List[int]:
        out = []
        for x in sorted(set(a)):
            if x in b:
                out.append(x)
        return out
```

## Approach 1: Two pointers
**Idea.** Advance the smaller head; emit on equality.

**Why it works.** Both lists are sorted, so a head smaller than the other head is smaller than everything remaining in the other list and cannot be common [Certain].

**Complexity.** Time O(n + m), space O(1) besides the output [Certain].

```python
class Solution:
    def intersection(self, a: List[int], b: List[int]) -> List[int]:
        out = []
        i = j = 0
        while i < len(a) and j < len(b):
            if a[i] == b[j]:
                if not out or out[-1] != a[i]:
                    out.append(a[i])
                i += 1
                j += 1
            elif a[i] < b[j]:
                i += 1
            else:
                j += 1
        return out
```

## Interview choice
Approach 1 [Likely]; ask whether duplicates should be kept.
