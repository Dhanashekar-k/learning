# 47. Permutations II: solutions

[LeetCode 47](https://leetcode.com/problems/permutations-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Permutations may come in any order; the checker sorts them.

## Brute force
**Idea.** All orderings into a set.

**Complexity.** Time O(n! · n), space O(n! · n) [Certain].

```python
from itertools import permutations

class Solution:
    def permuteUnique(self, nums: List[int]) -> List[List[int]]:
        return [list(p) for p in set(permutations(nums))]
```

## Approach 1: Sorted backtracking with a duplicate skip
**Idea.** Use equal values in index order only. Backtracking is taught on Day 19.

**Why it works.** Forcing equal values to be used left to right picks one representative ordering among identical permutations, and every distinct permutation has exactly one such representative [Certain].

**Complexity.** Time O(distinct permutations · n), space O(n) besides the output [Certain].

```python
class Solution:
    def permuteUnique(self, nums: List[int]) -> List[List[int]]:
        a = sorted(nums)
        n = len(a)
        used = [False] * n
        out, cur = [], []

        def go():
            if len(cur) == n:
                out.append(cur[:])
                return
            for i in range(n):
                if used[i] or (i > 0 and a[i] == a[i - 1] and not used[i - 1]):
                    continue
                used[i] = True
                cur.append(a[i])
                go()
                cur.pop()
                used[i] = False

        go()
        return out
```

## Interview choice
Approach 1 [Likely].
