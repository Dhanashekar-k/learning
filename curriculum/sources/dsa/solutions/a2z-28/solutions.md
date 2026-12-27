# 4 Sum: solutions

[4Sum (LeetCode 18, Striver A2Z item)](https://leetcode.com/problems/4sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Quadruple order and the order inside the list do not matter; the checker sorts both.

## Brute force
**Idea.** Every index quadruple, deduplicated by sorted value tuples.

**Complexity.** Time O(n^4), space O(answers) [Certain].

```python
from itertools import combinations

class Solution:
    def fourSum(self, nums: List[int], target: int) -> List[List[int]]:
        seen = set()
        for q in combinations(nums, 4):
            if sum(q) == target:
                seen.add(tuple(sorted(q)))
        return [list(q) for q in seen]
```

## Approach 1: Sort, two fixed indices, two pointers
**Idea.** Reduce to 2Sum on the sorted suffix. Two pointers are taught on Day 4.

**Why it works.** For fixed i < j the remaining two values come from the sorted suffix; the two-pointer scan visits every pair whose sum could equal the remainder, moving the pointer that cannot be part of a solution. Skipping equal neighbours at each level emits each value quadruple once [Certain].

**Complexity.** Time O(n^3), space O(1) besides the output and the sort [Certain].

```python
class Solution:
    def fourSum(self, nums: List[int], target: int) -> List[List[int]]:
        a = sorted(nums)
        n, out = len(a), []
        for i in range(n - 3):
            if i and a[i] == a[i - 1]:
                continue
            for j in range(i + 1, n - 2):
                if j > i + 1 and a[j] == a[j - 1]:
                    continue
                lo, hi = j + 1, n - 1
                need = target - a[i] - a[j]
                while lo < hi:
                    s = a[lo] + a[hi]
                    if s < need:
                        lo += 1
                    elif s > need:
                        hi -= 1
                    else:
                        out.append([a[i], a[j], a[lo], a[hi]])
                        lo += 1
                        while lo < hi and a[lo] == a[lo - 1]:
                            lo += 1
                        hi -= 1
        return out
```

## Interview choice
Approach 1 [Likely]; generalise to kSum by recursion if asked.
