# 740. Delete and Earn: solutions

[LeetCode 740](https://leetcode.com/problems/delete-and-earn/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every set of distinct values with no two consecutive.

**Complexity.** Time O(2^D · D), space O(D) [Certain].

```python
from collections import Counter

class Solution:
    def deleteAndEarn(self, nums: List[int]) -> int:
        cnt = Counter(nums)
        vals = sorted(cnt)
        best = 0
        for mask in range(1 << len(vals)):
            chosen = [vals[i] for i in range(len(vals)) if mask >> i & 1]
            if all(b - a > 1 for a, b in zip(chosen, chosen[1:])):
                best = max(best, sum(v * cnt[v] for v in chosen))
        return best
```

## Approach 1: House Robber over an array of values
**Idea.** gain[v] = v · count(v); no two adjacent values may both be taken. House Robber is taught on Day 29.

**Why it works.** Taking any copy of v removes all v − 1 and v + 1, after which all copies of v can be taken with no further loss; so a solution is a set of values with no two consecutive, worth the sum of gain[v]. That is House Robber on the gain array [Certain].

**Complexity.** Time O(n + M) for M = max value, space O(M) [Certain].

```python
class Solution:
    def deleteAndEarn(self, nums: List[int]) -> int:
        gain = [0] * (max(nums) + 1)
        for x in nums:
            gain[x] += x
        prev = cur = 0
        for g in gain:
            prev, cur = cur, max(cur, prev + g)
        return cur
```

## Approach 2: House Robber over sorted distinct values
**Idea.** Walk the sorted distinct values; consecutive values conflict, values with a gap do not.

**Why it works.** Same reduction; when the previous value is v − 1 the robber recurrence applies, otherwise the new value can be added to the best so far [Certain].

**Complexity.** Time O(n + D log D), space O(D) [Certain].

```python
from collections import Counter

class Solution:
    def deleteAndEarn(self, nums: List[int]) -> int:
        cnt = Counter(nums)
        prev = cur = 0
        last = None
        for v in sorted(cnt):
            g = v * cnt[v]
            if last is not None and v == last + 1:
                prev, cur = cur, max(cur, prev + g)
            else:
                prev, cur = cur, cur + g
            last = v
        return cur
```

## Interview choice
Approach 1 [Likely]; say "this is House Robber on value buckets" first.
