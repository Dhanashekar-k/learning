# Largest Divisible Subset: solutions

[Largest Divisible Subset](https://leetcode.com/problems/largest-divisible-subset/) (LeetCode 368) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Any largest valid subset is accepted; the checker validates divisibility and size.

## Brute force
**Idea.** Every subset, largest valid one.

**Complexity.** Time O(2^n · n^2), space O(n) [Certain].

```python
class Solution:
    def largestDivisibleSubset(self, nums: List[int]) -> List[int]:
        n, best = len(nums), []
        for mask in range(1, 1 << n):
            sub = [nums[i] for i in range(n) if mask >> i & 1]
            if len(sub) > len(best) and all(a % b == 0 or b % a == 0 for i, a in enumerate(sub) for b in sub[i + 1:]):
                best = sub
        return best
```

## Approach 1: Sort, then longest divisible chain with parents
**Idea.** LIS-style DP where "increasing" means "divisible by". LIS DP is taught on Day 30.

**Why it works.** In a sorted valid set each element divides the next. Conversely, if each element of a sorted list divides the next, divisibility is transitive, so every pair divides. So valid sets are exactly divisible chains, and the DP finds a longest chain ending at each index [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def largestDivisibleSubset(self, nums: List[int]) -> List[int]:
        a = sorted(nums)
        n = len(a)
        size, parent = [1] * n, [-1] * n
        for i in range(n):
            for j in range(i):
                if a[i] % a[j] == 0 and size[j] + 1 > size[i]:
                    size[i], parent[i] = size[j] + 1, j
        i = max(range(n), key=size.__getitem__)
        out = []
        while i != -1:
            out.append(a[i])
            i = parent[i]
        return out[::-1]
```

## Interview choice
Approach 1 [Likely]; prove the transitivity step aloud.
