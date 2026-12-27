# 300. Longest Increasing Subsequence: solutions

[LeetCode 300](https://leetcode.com/problems/longest-increasing-subsequence/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every subsequence, checked for strict increase.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def lengthOfLIS(self, nums: List[int]) -> int:
        n, best = len(nums), 0
        for mask in range(1, 1 << n):
            seq = [nums[i] for i in range(n) if mask >> i & 1]
            if all(a < b for a, b in zip(seq, seq[1:])):
                best = max(best, len(seq))
        return best
```

## Approach 1: O(n^2) DP on the last element
**Idea.** `dp[i]` = longest increasing subsequence ending at i = 1 + max dp[j] over j < i with nums[j] < nums[i]. Taught on Day 30.

**Why it works.** Removing the last element of an increasing subsequence ending at i leaves one ending at some j < i with a smaller value; so the recurrence covers every candidate [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def lengthOfLIS(self, nums: List[int]) -> int:
        dp = [1] * len(nums)
        for i in range(len(nums)):
            for j in range(i):
                if nums[j] < nums[i] and dp[j] + 1 > dp[i]:
                    dp[i] = dp[j] + 1
        return max(dp)
```

## Approach 2: Smallest tails with binary search (patience sorting)
**Idea.** Keep the smallest possible tail for each length; replace with binary search. Binary search is taught on Day 10.

**Why it works.** Invariant: after processing a prefix, tails[k] is the smallest last value of an increasing subsequence of length k + 1 in that prefix, and tails is strictly increasing. For a new x, the subsequences it can extend are those with tail < x; the longest has length i = bisect_left(tails, x), so x creates a length i + 1 subsequence ending in x, which is a smaller tail than tails[i] (or a new length). No other tail can improve [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from bisect import bisect_left

class Solution:
    def lengthOfLIS(self, nums: List[int]) -> int:
        tails = []
        for x in nums:
            i = bisect_left(tails, x)
            if i == len(tails):
                tails.append(x)
            else:
                tails[i] = x
        return len(tails)
```

## Approach 3: Fenwick tree over values
**Idea.** Process elements left to right; the best length ending at x is 1 + the maximum dp over values smaller than x, read as a prefix maximum from a Fenwick tree indexed by compressed value. Fenwick trees are taught on Day 41.

**Why it works.** Same recurrence as Approach 1; the prefix-maximum query over values < x returns exactly max dp[j] over earlier j with nums[j] < nums[i] [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def lengthOfLIS(self, nums: List[int]) -> int:
        rank = {v: i + 1 for i, v in enumerate(sorted(set(nums)))}
        m = len(rank)
        tree = [0] * (m + 1)
        best = 0
        for x in nums:
            r = rank[x]
            i, q = r - 1, 0
            while i > 0:
                q = max(q, tree[i])
                i -= i & -i
            cur = q + 1
            best = max(best, cur)
            i = r
            while i <= m:
                if tree[i] < cur:
                    tree[i] = cur
                i += i & -i
        return best
```

## Interview choice
Approach 1 first, then Approach 2 for the follow-up [Likely]; Approach 3 is worth knowing when you also need counts or weighted versions.
