# 410. Split Array Largest Sum: solutions

[LeetCode 410](https://leetcode.com/problems/split-array-largest-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every placement of k − 1 cuts.

**Complexity.** Time O(C(n − 1, k − 1) · n), space O(k) [Certain].

```python
from itertools import combinations

class Solution:
    def splitArray(self, nums: List[int], k: int) -> int:
        n = len(nums)
        best = float("inf")
        for cuts in combinations(range(1, n), k - 1):
            b = (0,) + cuts + (n,)
            best = min(best, max(sum(nums[x:y]) for x, y in zip(b, b[1:])))
        return best
```

## Approach 1: Binary search on the cap with a greedy check
**Idea.** The smallest feasible largest sum. Taught on Day 11.

**Why it works.** Greedy packing minimises the number of parts for a cap L (closing a part later never hurts), so feasible(L) is exact; it is monotone in L, and with at most k parts we can split further to exactly k because every element ≤ L [Certain].

**Complexity.** Time O(n log Σ), space O(1) [Certain].

```python
class Solution:
    def splitArray(self, nums: List[int], k: int) -> int:
        def parts(cap):
            count, cur = 1, 0
            for x in nums:
                if cur + x > cap:
                    count += 1
                    cur = 0
                cur += x
            return count

        lo, hi = max(nums), sum(nums)
        while lo < hi:
            mid = (lo + hi) // 2
            if parts(mid) <= k:
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Approach 2: DP over prefixes and part counts
**Idea.** dp[j][i] = best largest sum for the first i values in j parts.

**Why it works.** The last part is nums[p:i] for some p ≥ j − 1, and the rest is an optimal (j − 1)-part split of nums[:p] [Certain].

**Complexity.** Time O(k · n^2), space O(n) [Certain].

```python
class Solution:
    def splitArray(self, nums: List[int], k: int) -> int:
        n = len(nums)
        pre = [0]
        for x in nums:
            pre.append(pre[-1] + x)
        INF = float("inf")
        prev = [0] + [INF] * n
        for j in range(1, k + 1):
            cur = [INF] * (n + 1)
            for i in range(j, n + 1):
                for p in range(i - 1, j - 2, -1):
                    v = max(prev[p], pre[i] - pre[p])
                    if v < cur[i]:
                        cur[i] = v
                    if pre[i] - pre[p] >= cur[i]:
                        break
            prev = cur
        return prev[n]
```

## Interview choice
Approach 1 [Likely]; mention the DP as the slower exact alternative.
