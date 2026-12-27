# 62. Unique Paths: solutions

[LeetCode 62](https://leetcode.com/problems/unique-paths/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every path splits by its last move.

**Complexity.** Time O(C(m + n − 2, m − 1)), space O(m + n) recursion [Certain].

```python
class Solution:
    def uniquePaths(self, m: int, n: int) -> int:
        def paths(i, j):
            if i == 0 or j == 0:
                return 1
            return paths(i - 1, j) + paths(i, j - 1)
        return paths(m - 1, n - 1)
```

## Approach 1: Grid DP with one row
**Idea.** Paths into a cell = paths from above + paths from the left. Taught on Day 31.

**Why it works.** The last move into (i, j) is down from (i − 1, j) or right from (i, j − 1), and these sets of paths are disjoint [Certain].

**Complexity.** Time O(m·n), space O(n) [Certain].

```python
class Solution:
    def uniquePaths(self, m: int, n: int) -> int:
        row = [1] * n
        for _ in range(m - 1):
            for j in range(1, n):
                row[j] += row[j - 1]
        return row[-1]
```

## Approach 2: Binomial coefficient
**Idea.** Every path is a sequence of m − 1 downs and n − 1 rights; choose the positions of the downs.

**Why it works.** Paths correspond one to one with arrangements of the two move types, of which there are C(m + n − 2, m − 1) [Certain]. `math.comb` uses exact integers.

**Complexity.** Time O(min(m, n)) multiplications on small integers, space O(1) [Likely]; exact cost depends on math.comb's implementation.

```python
from math import comb

class Solution:
    def uniquePaths(self, m: int, n: int) -> int:
        return comb(m + n - 2, m - 1)
```

## Interview choice
Approach 1 [Likely]; give Approach 2 as the closed form once the DP is written.
