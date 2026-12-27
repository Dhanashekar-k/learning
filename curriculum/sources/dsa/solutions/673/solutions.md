# 673. Number of Longest Increasing Subsequence: solutions

[LeetCode 673](https://leetcode.com/problems/number-of-longest-increasing-subsequence/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every subsequence, counted by length.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def findNumberOfLIS(self, nums: List[int]) -> int:
        n = len(nums)
        best, cnt = 0, 0
        for mask in range(1, 1 << n):
            seq = [nums[i] for i in range(n) if mask >> i & 1]
            if all(a < b for a, b in zip(seq, seq[1:])):
                if len(seq) > best:
                    best, cnt = len(seq), 1
                elif len(seq) == best:
                    cnt += 1
        return cnt
```

## Approach 1: O(n^2) DP with lengths and counts
**Idea.** For each end, the best length and the number of ways. LIS DP is taught on Day 30.

**Why it works.** Every increasing subsequence ending at i is one ending at some j < i with nums[j] < nums[i], extended by i; grouping by j, the longest ones come from the j with the largest length, and their counts add [Certain].

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def findNumberOfLIS(self, nums: List[int]) -> int:
        n = len(nums)
        length = [1] * n
        count = [1] * n
        for i in range(n):
            for j in range(i):
                if nums[j] < nums[i]:
                    if length[j] + 1 > length[i]:
                        length[i], count[i] = length[j] + 1, count[j]
                    elif length[j] + 1 == length[i]:
                        count[i] += count[j]
        best = max(length)
        return sum(c for l, c in zip(length, count) if l == best)
```

## Approach 2: Fenwick tree of (length, count) over values
**Idea.** For each x left to right, query the best (length, count) among values < x with a Fenwick tree whose merge keeps the larger length and adds counts on ties. Fenwick trees are taught on Day 41.

**Why it works.** The merge is associative and commutative, so prefix queries over ranks below x return exactly the best length and its count among earlier smaller values, as in Approach 1 [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def findNumberOfLIS(self, nums: List[int]) -> int:
        rank = {v: i + 1 for i, v in enumerate(sorted(set(nums)))}
        m = len(rank)
        L = [0] * (m + 1)
        C = [0] * (m + 1)

        def merge(l1, c1, l2, c2):
            if l1 > l2:
                return l1, c1
            if l2 > l1:
                return l2, c2
            return l1, c1 + c2

        for x in nums:
            r = rank[x]
            i, bl, bc = r - 1, 0, 0
            while i > 0:
                bl, bc = merge(bl, bc, L[i], C[i])
                i -= i & -i
            cur_l, cur_c = (bl + 1, bc) if bl else (1, 1)
            i = r
            while i <= m:
                L[i], C[i] = merge(L[i], C[i], cur_l, cur_c)
                i += i & -i
        i, bl, bc = m, 0, 0
        while i > 0:
            bl, bc = merge(bl, bc, L[i], C[i])
            i -= i & -i
        return bc
```

## Interview choice
Approach 1 [Likely]; n ≤ 2000 makes it the expected answer.
