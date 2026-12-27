# 1512. Number of Good Pairs: solutions

[LeetCode 1512](https://leetcode.com/problems/number-of-good-pairs/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Check every pair of indices.

**Complexity.** Time O(n^2), space O(1) [Certain]. At n ≤ 100 this is about 5000 checks and is accepted [Likely].

```python
class Solution:
    def numIdenticalPairs(self, nums: List[int]) -> int:
        n = len(nums)
        return sum(1 for i in range(n) for j in range(i + 1, n) if nums[i] == nums[j])
```

## Approach 1: Running count of earlier copies
**Idea.** Each element pairs with every earlier element of the same value, so add the current count before incrementing it. Counting is taught on Day 3 (`dict` on Day 1).

**Why it works.** Invariant: before processing index `j`, `seen[v]` is the number of indices `i < j` with value `v`. The good pairs ending at `j` are exactly those indices, so the total over all `j` counts every pair once [Certain].

**Complexity.** Time O(n), space O(d) for d distinct values [Certain].

```python
class Solution:
    def numIdenticalPairs(self, nums: List[int]) -> int:
        seen = {}
        total = 0
        for x in nums:
            c = seen.get(x, 0)
            total += c
            seen[x] = c + 1
        return total
```

## Approach 2: Count, then choose two
**Idea.** A value with c copies contributes c·(c − 1)/2 pairs; sum that over values.

**Why it works.** Good pairs with value v are exactly the 2-element subsets of v's c positions, and there are C(c, 2) of them [Certain].

**Complexity.** Time O(n), space O(d) [Certain].

```python
from collections import Counter

class Solution:
    def numIdenticalPairs(self, nums: List[int]) -> int:
        return sum(c * (c - 1) // 2 for c in Counter(nums).values())
```

## Approach 3: Counting array over the value range
**Idea.** Values are between 1 and 100, so a list of 101 counts replaces the dict; otherwise identical to Approach 1.

**Why it works.** Same invariant as Approach 1 with `cnt[v]` as the count of earlier copies [Certain].

**Complexity.** Time O(n), space O(R) with R = 101 [Certain].

```python
class Solution:
    def numIdenticalPairs(self, nums: List[int]) -> int:
        cnt = [0] * 101
        total = 0
        for x in nums:
            total += cnt[x]
            cnt[x] += 1
        return total
```

## Interview choice
Approach 1 [Likely]: it is the pattern ("each new element pairs with every earlier match") that the next drills (2006, Two Sum, Subarray Sum Equals K) reuse. Mention Approach 2 as the closed form; it is the same count organised by value.
