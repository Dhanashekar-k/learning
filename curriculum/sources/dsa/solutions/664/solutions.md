# 664. Strange Printer: solutions

[LeetCode 664](https://leetcode.com/problems/strange-printer/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** BFS over canvas states.

**Complexity.** Time exponential, space exponential [Certain].

```python
from collections import deque

class Solution:
    def strangePrinter(self, s: str) -> int:
        n = len(s)
        chars = sorted(set(s))
        start, target = (None,) * n, tuple(s)
        dist = {start: 0}
        q = deque([start])
        while q:
            st = q.popleft()
            if st == target:
                return dist[st]
            for i in range(n):
                for j in range(i, n):
                    for c in chars:
                        nxt = st[:i] + (c,) * (j - i + 1) + st[j + 1:]
                        if nxt not in dist:
                            dist[nxt] = dist[st] + 1
                            q.append(nxt)
        return 0
```

## Approach 1: Interval DP with equal-letter merges
**Idea.** The last letter is printed alone or with an earlier equal letter. Taught on Day 43.

**Why it works.** Either s[j] gets a stroke of its own (f(i, j − 1) + 1), or the stroke that sets s[j] also sets an earlier equal letter s[k]; that stroke can be made the first one over [k, j], after which the inside (k, j) is printed on top of it independently, giving f(i, k) + f(k + 1, j − 1) [Likely]. The checker compares this against the exhaustive canvas search on small inputs.

**Complexity.** Time O(n³), space O(n²) [Certain].

```python
class Solution:
    def strangePrinter(self, s: str) -> int:
        t = []
        for ch in s:
            if not t or t[-1] != ch:
                t.append(ch)
        n = len(t)
        dp = [[0] * n for _ in range(n)]
        for i in range(n - 1, -1, -1):
            dp[i][i] = 1
            for j in range(i + 1, n):
                best = dp[i][j - 1] + 1
                for k in range(i, j):
                    if t[k] == t[j]:
                        v = dp[i][k] + (dp[k + 1][j - 1] if k + 1 <= j - 1 else 0)
                        if v < best:
                            best = v
                dp[i][j] = best
        return dp[0][n - 1]
```

## Interview choice
Approach 1 [Likely].
