# 76. Minimum Window Substring: solutions

[LeetCode 76](https://leetcode.com/problems/minimum-window-substring/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** From each start, extend until the window covers `t`; keep the shortest.

**Complexity.** Time O(m^2·σ) with σ the alphabet size (the coverage test compares counts), space O(σ) [Certain].

```python
from collections import Counter

class Solution:
    def minWindow(self, s: str, t: str) -> str:
        need = Counter(t)
        best = ""
        for i in range(len(s)):
            have = Counter()
            for j in range(i, len(s)):
                have[s[j]] += 1
                if all(have[c] >= k for c, k in need.items()):
                    if not best or j - i + 1 < len(best):
                        best = s[i:j + 1]
                    break
        return best
```

## Approach 1: Sliding window with a `missing` counter
**Idea.** Extend the right edge until nothing is missing, then shrink the left edge while coverage holds, recording the shortest window. Taught on Day 5.

**Why it works.** Invariant: `need[c]` is t's count of c minus the window's count of c (negative means surplus), and `missing` is the sum of the positive parts. When `missing` is 0 the window covers `t`; shrinking until removing `s[l]` would uncover a needed letter gives the shortest covering window ending at r. Every right edge is considered, and the left edge never needs to move back, because a covering window stays covering when it grows on the right [Certain].

**Complexity.** Time O(m + n), space O(σ) [Certain].

```python
from collections import Counter

class Solution:
    def minWindow(self, s: str, t: str) -> str:
        need = Counter(t)
        missing = len(t)
        l = 0
        best = (0, 0)                       # empty window
        for r, c in enumerate(s):
            if need[c] > 0:
                missing -= 1
            need[c] -= 1
            while missing == 0:
                if best == (0, 0) or r + 1 - l < best[1] - best[0]:
                    best = (l, r + 1)
                need[s[l]] += 1
                if need[s[l]] > 0:
                    missing += 1
                l += 1
        return s[best[0]:best[1]]
```

## Approach 2: Window over the filtered positions
**Idea.** Keep only the positions of `s` whose letter occurs in `t`, then run the same window over that shorter list, measuring windows by their original positions.

**Why it works.** An optimal window starts and ends on letters of `t` (otherwise it could be trimmed), so restricting edges to those positions loses nothing; the counting logic is unchanged [Certain].

**Complexity.** Time O(m + n), space O(m) for the filtered list [Certain]. Faster in practice when `s` is long and mostly made of letters not in `t`.

```python
from collections import Counter

class Solution:
    def minWindow(self, s: str, t: str) -> str:
        need = Counter(t)
        pos = [(i, c) for i, c in enumerate(s) if c in need]
        missing = len(t)
        l = 0
        best = None
        for r in range(len(pos)):
            c = pos[r][1]
            if need[c] > 0:
                missing -= 1
            need[c] -= 1
            while missing == 0:
                start, end = pos[l][0], pos[r][0]
                if best is None or end - start < best[1] - best[0]:
                    best = (start, end)
                lc = pos[l][1]
                need[lc] += 1
                if need[lc] > 0:
                    missing += 1
                l += 1
        return "" if best is None else s[best[0]:best[1] + 1]
```

## Interview choice
Approach 1 [Likely]: it is the canonical hard window problem, and the explanation that matters is the `missing` counter (change it only when a count crosses zero). Mention Approach 2 as a practical speed-up when `t` uses few distinct letters.
