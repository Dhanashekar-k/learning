# 416. Partition Equal Subset Sum: solutions

[LeetCode 416](https://leetcode.com/problems/partition-equal-subset-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every subset, checked against half the total.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def canPartition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2:
            return False
        n = len(nums)
        return any(sum(nums[i] for i in range(n) if mask >> i & 1) == total // 2 for mask in range(1 << n))
```

## Approach 1: 0/1 knapsack over sums, one row downward
**Idea.** Reachable subset sums up to the target, updated per element from high sums to low. Taught on Day 31.

**Why it works.** Invariant: after processing a prefix of the array, can[s] says whether some subset of that prefix sums to s. Going downward, can[s − x] still describes subsets without x when it is read, so x is used at most once [Certain].

**Complexity.** Time O(n · target), space O(target) [Certain].

```python
class Solution:
    def canPartition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2:
            return False
        target = total // 2
        can = [True] + [False] * target
        for x in nums:
            for s in range(target, x - 1, -1):
                if can[s - x]:
                    can[s] = True
            if can[target]:
                return True
        return can[target]
```

## Approach 2: Bitset of reachable sums
**Idea.** Store the reachable sums as bits of one Python integer; adding x is `bits |= bits << x`. Bit tricks are taught on Day 36.

**Why it works.** Bit s is set exactly when s is a subset sum; shifting by x adds x to every existing sum, and OR keeps the old ones, which is the same update as Approach 1 done on all sums at once [Certain].

**Complexity.** Time O(n · total / 64) word operations, space O(total) bits [Certain].

```python
class Solution:
    def canPartition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2:
            return False
        bits = 1
        for x in nums:
            bits |= bits << x
        return bool(bits >> (total // 2) & 1)
```

## Approach 3: Set of reachable sums
**Idea.** Keep a set of reachable sums capped at the target.

**Why it works.** Same invariant as Approach 1, stored sparsely; building the new set from the old one prevents reusing x [Certain].

**Complexity.** Time O(n · target), space O(target) [Certain].

```python
class Solution:
    def canPartition(self, nums: List[int]) -> bool:
        total = sum(nums)
        if total % 2:
            return False
        target = total // 2
        sums = {0}
        for x in nums:
            sums |= {s + x for s in sums if s + x <= target}
            if target in sums:
                return True
        return False
```

## Interview choice
Approach 1 [Likely]; explain the downward loop. Approach 2 is a strong follow-up for speed in Python.
