# 943. Find the Shortest Superstring: solutions

[LeetCode 943](https://leetcode.com/problems/find-the-shortest-superstring/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Any shortest superstring is accepted; the checker verifies length and containment.

## Brute force
**Idea.** All orders with largest-overlap merges.

**Complexity.** Time O(n! · n · L), space O(n · L) [Certain].

```python
from itertools import permutations

class Solution:
    def shortestSuperstring(self, words: List[str]) -> str:
        def merge(a, b):
            for k in range(min(len(a), len(b)), 0, -1):
                if a.endswith(b[:k]):
                    return a + b[k:]
            return a + b

        best = None
        for p in permutations(words):
            s = p[0]
            for w in p[1:]:
                s = merge(s, w)
            if best is None or len(s) < len(best):
                best = s
        return best
```

## Approach 1: Held-Karp over (set, last word)
**Idea.** TSP-style bitmask DP on overlaps. Taught on Day 43.

**Why it works.** Since no word contains another, each word's added length depends only on its predecessor; the best order of a set ending at a word extends optimally from the best order of the set without it [Certain].

**Complexity.** Time O(2^n · n²), space O(2^n · n) [Certain].

```python
class Solution:
    def shortestSuperstring(self, words: List[str]) -> str:
        n = len(words)
        ov = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i != j:
                    a, b = words[i], words[j]
                    for k in range(min(len(a), len(b)), 0, -1):
                        if a.endswith(b[:k]):
                            ov[i][j] = k
                            break
        full = (1 << n) - 1
        dp = [[-1] * n for _ in range(1 << n)]
        par = [[-1] * n for _ in range(1 << n)]
        for i in range(n):
            dp[1 << i][i] = 0
        for mask in range(1, 1 << n):
            row = dp[mask]
            for last in range(n):
                v0 = row[last]
                if v0 < 0:
                    continue
                for nxt in range(n):
                    if mask >> nxt & 1:
                        continue
                    nm = mask | 1 << nxt
                    v = v0 + ov[last][nxt]
                    if v > dp[nm][nxt]:
                        dp[nm][nxt] = v
                        par[nm][nxt] = last
        last = max(range(n), key=lambda i: dp[full][i])
        order, mask = [], full
        while last != -1:
            order.append(last)
            p = par[mask][last]
            mask ^= 1 << last
            last = p
        order.reverse()
        s = words[order[0]]
        for a, b in zip(order, order[1:]):
            s += words[b][ov[a][b]:]
        return s
```

## Interview choice
Approach 1 [Likely].
