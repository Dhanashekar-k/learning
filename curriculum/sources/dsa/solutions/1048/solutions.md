# 1048. Longest String Chain: solutions

[LeetCode 1048](https://leetcode.com/problems/longest-string-chain/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** LIS-style DP over words sorted by length, testing every pair.

**Complexity.** Time O(n^2 · L), space O(n) [Certain].

```python
class Solution:
    def longestStrChain(self, words: List[str]) -> int:
        def pred(a, b):
            if len(b) != len(a) + 1:
                return False
            i = skipped = 0
            for c in b:
                if i < len(a) and a[i] == c:
                    i += 1
                else:
                    skipped += 1
            return i == len(a) and skipped == 1

        ws = sorted(words, key=len)
        dp = [1] * len(ws)
        for j in range(len(ws)):
            for i in range(j):
                if pred(ws[i], ws[j]):
                    dp[j] = max(dp[j], dp[i] + 1)
        return max(dp)
```

## Approach 1: Generate predecessors by deletion
**Idea.** For each word, look up its one-letter deletions. Hash maps are taught on Day 3, subsequence DP on Day 30.

**Why it works.** w' is a predecessor of w exactly when w' equals w with one letter removed; all predecessors are shorter, so processing by length makes their values final [Certain].

**Complexity.** Time O(n log n + n · L^2), space O(n · L) [Certain].

```python
class Solution:
    def longestStrChain(self, words: List[str]) -> int:
        best = {}
        for w in sorted(words, key=len):
            best[w] = 1 + max((best.get(w[:i] + w[i + 1:], 0) for i in range(len(w))), default=0)
        return max(best.values())
```

## Interview choice
Approach 1 [Likely]: short and uses the length bound well.
