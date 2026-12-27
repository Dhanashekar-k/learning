# 1899. Merge Triplets to Form Target Triplet: solutions

[LeetCode 1899](https://leetcode.com/problems/merge-triplets-to-form-target-triplet/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every non-empty subset's coordinate-wise maximum.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def mergeTriplets(self, triplets: List[List[int]], target: List[int]) -> bool:
        n = len(triplets)
        for mask in range(1, 1 << n):
            chosen = [triplets[i] for i in range(n) if mask >> i & 1]
            if [max(t[k] for t in chosen) for k in range(3)] == list(target):
                return True
        return False
```

## Approach 1: Keep the safe triplets, check each coordinate
**Idea.** Ignore any triplet that overshoots; see whether the rest reach each target coordinate. Greedy is taught on Day 32.

**Why it works.** Merging is a coordinate-wise max, so the result of merging a set is its max, independent of order. A triplet exceeding target anywhere makes that coordinate too large forever, so it is never usable. Every other triplet only raises coordinates to values ≤ target, so including all of them is best; their max equals target exactly when each coordinate is attained [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def mergeTriplets(self, triplets: List[List[int]], target: List[int]) -> bool:
        x, y, z = target
        fx = fy = fz = False
        for a, b, c in triplets:
            if a <= x and b <= y and c <= z:
                fx |= a == x
                fy |= b == y
                fz |= c == z
        return fx and fy and fz
```

## Approach 2: Merge all safe triplets and compare
**Idea.** Take the running coordinate-wise max of the safe triplets and compare it with target.

**Why it works.** Same argument as Approach 1: the max over all safe triplets is the best reachable triplet [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def mergeTriplets(self, triplets: List[List[int]], target: List[int]) -> bool:
        best = [0, 0, 0]
        for t in triplets:
            if all(t[k] <= target[k] for k in range(3)):
                best = [max(best[k], t[k]) for k in range(3)]
        return best == list(target)
```

## Interview choice
Approach 1 [Likely]; lead with "merge is a max, so discard anything that overshoots".
