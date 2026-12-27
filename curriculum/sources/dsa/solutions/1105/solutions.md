# 1105. Filling Bookcase Shelves: solutions

[LeetCode 1105](https://leetcode.com/problems/filling-bookcase-shelves/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Choose the size of each next shelf, recursively.

**Complexity.** Time exponential, space O(n) [Certain].

```python
class Solution:
    def minHeightShelves(self, books: List[List[int]], shelfWidth: int) -> int:
        def go(i):
            if i == len(books):
                return 0
            best, w, h = float("inf"), 0, 0
            for j in range(i, len(books)):
                w += books[j][0]
                if w > shelfWidth:
                    break
                h = max(h, books[j][1])
                best = min(best, h + go(j + 1))
            return best
        return go(0)
```

## Approach 1: DP over where the last shelf starts
**Idea.** dp over prefixes, scanning the last shelf backwards. 1-D DP is taught on Day 29.

**Why it works.** In any arrangement of the first i books, the last shelf holds some contiguous run j..i−1 that fits, and the shelves before it arrange the first j books, optimally in an optimal arrangement. Scanning j downward keeps the run's width and tallest book in O(1) per step [Certain].

**Complexity.** Time O(n · min(n, shelfWidth)), space O(n) [Certain].

```python
class Solution:
    def minHeightShelves(self, books: List[List[int]], shelfWidth: int) -> int:
        n = len(books)
        dp = [0] + [float("inf")] * n
        for i in range(1, n + 1):
            w = h = 0
            for j in range(i - 1, -1, -1):
                w += books[j][0]
                if w > shelfWidth:
                    break
                h = max(h, books[j][1])
                if dp[j] + h < dp[i]:
                    dp[i] = dp[j] + h
        return dp[n]
```

## Interview choice
Approach 1 [Likely]; show the greedy counterexample first.
