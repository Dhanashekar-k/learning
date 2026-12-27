# Matrix chain multiplication: solutions

[Matrix chain multiplication](https://www.geeksforgeeks.org/problems/matrix-chain-multiplication0303/1) (GeeksforGeeks) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

The signature `matrixMultiplication(self, arr)` is chosen here; the site's own name and parameters may differ [Unclear].

## Brute force
**Idea.** Every top-level split, recursively.

**Complexity.** Time exponential (Catalan number of splits), space O(n) [Certain].

```python
class Solution:
    def matrixMultiplication(self, arr: List[int]) -> int:
        def go(i, j):                 # matrices i..j, matrix t is arr[t-1] x arr[t]
            if i == j:
                return 0
            return min(go(i, k) + go(k + 1, j) + arr[i - 1] * arr[k] * arr[j] for k in range(i, j))
        return go(1, len(arr) - 1)
```

## Approach 1: Bottom-up interval DP
**Idea.** Table of best costs per sub-chain, by increasing length. Interval DP is taught on Day 43.

**Why it works.** The last multiplication of an optimal order for matrices i..j splits them at some k into two products computed optimally (otherwise replacing either side lowers the cost); the last step costs arr[i−1] · arr[k] · arr[j]. Shorter intervals are filled first, so both sides are ready [Certain].

**Complexity.** Time O(n^3), space O(n^2) [Certain].

```python
class Solution:
    def matrixMultiplication(self, arr: List[int]) -> int:
        m = len(arr) - 1
        dp = [[0] * (m + 1) for _ in range(m + 1)]
        for length in range(2, m + 1):
            for i in range(1, m - length + 2):
                j = i + length - 1
                a = arr[i - 1] * arr[j]
                dp[i][j] = min(dp[i][k] + dp[k + 1][j] + a * arr[k] for k in range(i, j))
        return dp[1][m]
```

## Approach 2: Memoised recursion
**Idea.** The brute force with a cache on (i, j).

**Why it works.** Same recurrence; each state is computed once [Certain]. Depth is at most n.

**Complexity.** Time O(n^3), space O(n^2) [Certain].

```python
from functools import cache

class Solution:
    def matrixMultiplication(self, arr: List[int]) -> int:
        @cache
        def go(i, j):
            if i == j:
                return 0
            return min(go(i, k) + go(k + 1, j) + arr[i - 1] * arr[k] * arr[j] for k in range(i, j))
        return go(1, len(arr) - 1)
```

## Interview choice
Approach 2 to derive, Approach 1 to finish [Likely].
