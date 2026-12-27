# 2006. Count Number of Pairs With Absolute Difference K: solutions

[LeetCode 2006](https://leetcode.com/problems/count-number-of-pairs-with-absolute-difference-k/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Check every pair of indices.

**Complexity.** Time O(n^2), space O(1) [Certain]. About 2·10^4 checks at n = 200, accepted [Likely].

```python
class Solution:
    def countKDifference(self, nums: List[int], k: int) -> int:
        n = len(nums)
        return sum(1 for i in range(n) for j in range(i + 1, n) if abs(nums[i] - nums[j]) == k)
```

## Approach 1: Running count, look up both neighbours
**Idea.** For each `x`, count the earlier elements equal to `x − k` and `x + k`, then record `x`. Counting is taught on Day 3.

**Why it works.** Invariant: before index `j`, `seen[v]` counts earlier indices with value `v`. Every pair `(i, j)` with `|nums[i] − nums[j]| = k` is counted exactly once, at `j`, through whichever of the two keys `nums[i]` equals; the keys differ because k ≥ 1 [Certain].

**Complexity.** Time O(n), space O(d) [Certain].

```python
class Solution:
    def countKDifference(self, nums: List[int], k: int) -> int:
        seen = {}
        total = 0
        for x in nums:
            total += seen.get(x - k, 0) + seen.get(x + k, 0)
            seen[x] = seen.get(x, 0) + 1
        return total
```

## Approach 2: Count first, then multiply
**Idea.** Count all values; each value `v` pairs with every copy of `v + k`, contributing `cnt[v]·cnt[v + k]`.

**Why it works.** Every valid pair consists of one copy of some `v` and one copy of `v + k`; summing over the smaller value counts each pair once, regardless of index order [Certain].

**Complexity.** Time O(n), space O(d) [Certain].

```python
from collections import Counter

class Solution:
    def countKDifference(self, nums: List[int], k: int) -> int:
        cnt = Counter(nums)
        return sum(c * cnt[v + k] for v, c in list(cnt.items()))
```

## Approach 3: Counting array over the value range
**Idea.** Values are between 1 and 100, so a list of counts indexed by value replaces the dict in Approach 2.

**Why it works.** Same product argument as Approach 2, with `cnt[v]` from a list [Certain].

**Complexity.** Time O(n + R) with R = 101, space O(R) [Certain].

```python
class Solution:
    def countKDifference(self, nums: List[int], k: int) -> int:
        cnt = [0] * 101
        for x in nums:
            cnt[x] += 1
        return sum(cnt[v] * cnt[v + k] for v in range(1, 101 - k))
```

## Interview choice
Approach 1 [Likely]: it is the same "count earlier partners" pattern as Good Pairs and Two Sum, and it works for any value range. Approach 2 is the clean closed form; note that iterating over a `Counter` while reading missing keys from it would insert keys, which is why it loops over a copy of the items.
