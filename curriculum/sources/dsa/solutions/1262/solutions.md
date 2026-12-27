# 1262. Greatest Sum Divisible by Three: solutions

[LeetCode 1262](https://leetcode.com/problems/greatest-sum-divisible-by-three/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every subset.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def maxSumDivThree(self, nums: List[int]) -> int:
        n, best = len(nums), 0
        for mask in range(1 << n):
            s = sum(nums[i] for i in range(n) if mask >> i & 1)
            if s % 3 == 0 and s > best:
                best = s
        return best
```

## Approach 1: DP over remainders
**Idea.** Best sum for each remainder of the prefix. Remainder-state DP is taught on Day 33.

**Why it works.** A subset of the prefix plus x either skips x or takes it; taking it moves remainder r to (r + x) % 3. Keeping the best sum per remainder is enough because any future extension depends only on the remainder [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def maxSumDivThree(self, nums: List[int]) -> int:
        NEG = float("-inf")
        best = [0, NEG, NEG]
        for x in nums:
            nb = best[:]
            for r in range(3):
                if best[r] != NEG:
                    t = (r + x) % 3
                    if best[r] + x > nb[t]:
                        nb[t] = best[r] + x
            best = nb
        return best[0]
```

## Approach 2: Total minus the cheapest fix
**Idea.** If the total has remainder r, remove either the smallest element with remainder r, or the two smallest with remainder 3 − r, whichever is smaller. Greedy is taught on Day 32.

**Why it works.** Removing a set changes the remainder by its sum mod 3; the cheapest removal set with remainder r consists of one element ≡ r or two elements ≡ 3 − r (any larger removal set with that remainder contains one of these patterns, and removing extra elements only costs more, since values are positive) [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def maxSumDivThree(self, nums: List[int]) -> int:
        total = sum(nums)
        r = total % 3
        if r == 0:
            return total
        same = sorted(x for x in nums if x % 3 == r)
        other = sorted(x for x in nums if x % 3 == 3 - r)
        options = []
        if same:
            options.append(same[0])
        if len(other) >= 2:
            options.append(other[0] + other[1])
        return total - min(options) if options else 0
```

## Interview choice
Approach 1 [Likely]; it needs no case analysis.
