# 90. Subsets II: solutions

[LeetCode 90](https://leetcode.com/problems/subsets-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Outputs may be in any order; the checker compares them as collections of multisets and rejects duplicates.

## Brute force
**Idea.** All index subsets, sorted, deduplicated with a set.

**Complexity.** Time O(n·2^n·log n), space O(n·2^n) [Certain].

```python
class Solution:
    def subsetsWithDup(self, nums: List[int]) -> List[List[int]]:
        n, seen = len(nums), set()
        for mask in range(1 << n):
            seen.add(tuple(sorted(nums[i] for i in range(n) if mask >> i & 1)))
        return [list(t) for t in seen]
```

## Approach 1: Sorted backtracking, skip equal siblings
**Idea.** Record every node of the search tree; at each depth let only the first copy of a value open a branch. Taught on Day 19.

**Why it works.** After sorting, a sub-multiset is determined by how many copies of each value it takes. The search builds it in sorted order, always using the earliest available copies; the skip rule removes the branches that would use a later copy in place of an earlier one at the same position, which are exactly the duplicates [Certain].

**Complexity.** Time O(n·2^n) worst case, space O(n) besides the output [Certain].

```python
class Solution:
    def subsetsWithDup(self, nums: List[int]) -> List[List[int]]:
        a = sorted(nums)
        out, path = [], []

        def go(start):
            out.append(path[:])
            for i in range(start, len(a)):
                if i > start and a[i] == a[i - 1]:
                    continue
                path.append(a[i])
                go(i + 1)
                path.pop()

        go(0)
        return out
```

## Approach 2: Choose a count for each distinct value
**Idea.** Group equal values; for each distinct value with c copies, extend every subset so far with 0, 1, ..., c copies.

**Why it works.** A sub-multiset is exactly a choice of count per distinct value, and this enumerates each choice once [Certain].

**Complexity.** Time O(n · number of distinct subsets), space likewise [Certain].

```python
from collections import Counter

class Solution:
    def subsetsWithDup(self, nums: List[int]) -> List[List[int]]:
        out = [[]]
        for v, c in Counter(nums).items():
            out = [s + [v] * k for s in out for k in range(c + 1)]
        return out
```

## Interview choice
Approach 1 [Likely]; the `i > start` skip rule reappears in Combination Sum II and 3Sum. Approach 2 is a crisp alternative to mention.
