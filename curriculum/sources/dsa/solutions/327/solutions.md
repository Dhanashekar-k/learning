# 327. Count of Range Sum: solutions

[LeetCode 327](https://leetcode.com/problems/count-of-range-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** All ranges with running sums.

**Complexity.** Time O(n²), space O(1) [Certain].

```python
class Solution:
    def countRangeSum(self, nums: List[int], lower: int, upper: int) -> int:
        cnt = 0
        for i in range(len(nums)):
            s = 0
            for j in range(i, len(nums)):
                s += nums[j]
                if lower <= s <= upper:
                    cnt += 1
        return cnt
```

## Approach 1: Merge sort on prefix sums
**Idea.** Count cross pairs with two pointers, then merge. Divide and conquer from Day 13.

**Why it works.** Every pair i < j of prefix indices is either inside one half (counted recursively) or crosses; for crosses, sorted halves make the valid right values a contiguous window that moves monotonically with the left value [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def countRangeSum(self, nums: List[int], lower: int, upper: int) -> int:
        P = [0]
        for x in nums:
            P.append(P[-1] + x)

        def go(lo, hi):
            if hi - lo <= 1:
                return 0
            mid = (lo + hi) // 2
            cnt = go(lo, mid) + go(mid, hi)
            i = j = mid
            for left in P[lo:mid]:
                while i < hi and P[i] - left < lower:
                    i += 1
                while j < hi and P[j] - left <= upper:
                    j += 1
                cnt += j - i
            P[lo:hi] = sorted(P[lo:hi])
            return cnt

        return go(0, len(P))
```

## Approach 2: Fenwick tree over compressed prefix sums
**Idea.** Count earlier prefixes in a value window. Fenwick trees are taught on Day 41.

**Why it works.** Processing prefixes left to right, the tree holds counts of earlier P values; the answer for j is the count in [P[j] − upper, P[j] − lower], found by binary search on the compressed values [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from bisect import bisect_left, bisect_right

class Solution:
    def countRangeSum(self, nums: List[int], lower: int, upper: int) -> int:
        P = [0]
        for x in nums:
            P.append(P[-1] + x)
        vals = sorted(set(P))
        m = len(vals)
        tree = [0] * (m + 1)

        def prefix(i):
            s = 0
            while i > 0:
                s += tree[i]
                i -= i & -i
            return s

        cnt = 0
        for p in P:
            cnt += prefix(bisect_right(vals, p - lower)) - prefix(bisect_left(vals, p - upper))
            i = bisect_left(vals, p) + 1
            while i <= m:
                tree[i] += 1
                i += i & -i
        return cnt
```

## Interview choice
Approach 1 or 2 [Likely]; Approach 2 is easier to get right under pressure.
