# 2275. Largest Combination With Bitwise AND Greater Than Zero: solutions

[LeetCode 2275](https://leetcode.com/problems/largest-combination-with-bitwise-and-greater-than-zero/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** All subsets.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def largestCombination(self, candidates: List[int]) -> int:
        n, best = len(candidates), 0
        for mask in range(1, 1 << n):
            acc, k = -1, 0
            for i in range(n):
                if mask >> i & 1:
                    acc &= candidates[i]
                    k += 1
            if acc > 0:
                best = max(best, k)
        return best
```

## Approach 1: Count each bit position
**Idea.** Largest group sharing one bit. Bits are taught on Day 36.

**Why it works.** A positive AND has some bit b set in every member, so the subset fits inside group b; conversely group b's AND has bit b set [Certain].

**Complexity.** Time O(24 n), space O(1) [Certain].

```python
class Solution:
    def largestCombination(self, candidates: List[int]) -> int:
        return max(sum(x >> b & 1 for x in candidates) for b in range(24))
```

## Interview choice
Approach 1 [Likely].
