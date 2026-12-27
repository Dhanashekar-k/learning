# 354. Russian Doll Envelopes: solutions

[LeetCode 354](https://leetcode.com/problems/russian-doll-envelopes/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Sort, then the O(n^2) nesting DP.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def maxEnvelopes(self, envelopes: List[List[int]]) -> int:
        env = sorted(envelopes)
        dp = [1] * len(env)
        for j in range(len(env)):
            for i in range(j):
                if env[i][0] < env[j][0] and env[i][1] < env[j][1] and dp[i] + 1 > dp[j]:
                    dp[j] = dp[i] + 1
        return max(dp)
```

## Approach 1: Sort with a descending tie-break, then patience LIS
**Idea.** Reduce to LIS on heights. LIS in n log n is taught on Day 44.

**Why it works.** After sorting by width ascending and height descending, a strictly increasing subsequence of heights never takes two envelopes of the same width (their heights are non-increasing in order), so its widths are strictly increasing too; conversely every valid nesting appears as such a subsequence [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from bisect import bisect_left

class Solution:
    def maxEnvelopes(self, envelopes: List[List[int]]) -> int:
        tails = []
        for _, h in sorted(envelopes, key=lambda e: (e[0], -e[1])):
            i = bisect_left(tails, h)
            if i == len(tails):
                tails.append(h)
            else:
                tails[i] = h
        return len(tails)
```

## Interview choice
Approach 1 [Likely]; justify the tie-break with an example of equal widths.
