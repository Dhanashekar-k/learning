# Subsets I: solutions

[Subset Sums (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/subset-sums2234/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Sum each mask.

**Complexity.** Time O(2^n · n), space O(2^n) [Certain].

```python
class Solution:
    def subsetSums(self, arr: List[int]) -> List[int]:
        n = len(arr)
        return sorted(sum(arr[i] for i in range(n) if m >> i & 1) for m in range(1 << n))
```

## Approach 1: Take-or-skip with a running sum
**Idea.** One recursion leaf per subset. Taught on Day 19.

**Why it works.** Each leaf corresponds to one subset and holds its sum; the 2^n leaves are all subsets [Certain].

**Complexity.** Time O(2^n · n) including the sort, space O(n) recursion plus output [Certain].

```python
class Solution:
    def subsetSums(self, arr: List[int]) -> List[int]:
        out = []

        def go(i, s):
            if i == len(arr):
                out.append(s)
                return
            go(i + 1, s)
            go(i + 1, s + arr[i])

        go(0, 0)
        return sorted(out)
```

## Interview choice
Approach 1 [Likely].
