# 474. Ones and Zeroes: solutions

[LeetCode 474](https://leetcode.com/problems/ones-and-zeroes/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** All subsets.

**Complexity.** Time O(2^L · L), space O(L) [Certain].

```python
class Solution:
    def findMaxForm(self, strs: List[str], m: int, n: int) -> int:
        best = 0
        L = len(strs)
        for mask in range(1 << L):
            z = o = k = 0
            for i in range(L):
                if mask >> i & 1:
                    z += strs[i].count("0")
                    o += strs[i].count("1")
                    k += 1
            if z <= m and o <= n:
                best = max(best, k)
        return best
```

## Approach 1: 2-D 0/1 knapsack
**Idea.** Two budgets, value 1 per string. Knapsack is taught on Day 31.

**Why it works.** Processing strings one at a time with downward loops means dp[i − z][j − o] still excludes the current string, so each is counted at most once, and every subset within budget is represented [Certain].

**Complexity.** Time O(L · m · n), space O(m · n) [Certain].

```python
class Solution:
    def findMaxForm(self, strs: List[str], m: int, n: int) -> int:
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        for s in strs:
            z = s.count("0")
            o = len(s) - z
            if z > m or o > n:
                continue
            for i in range(m, z - 1, -1):
                row, src = dp[i], dp[i - z]
                for j in range(n, o - 1, -1):
                    v = src[j - o] + 1
                    if v > row[j]:
                        row[j] = v
        return dp[m][n]
```

## Interview choice
Approach 1 [Likely].
