# 525. Contiguous Array: solutions

[LeetCode 525](https://leetcode.com/problems/contiguous-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each start, extend and track the balance; record balanced lengths.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def findMaxLength(self, nums: List[int]) -> int:
        n = len(nums)
        best = 0
        for i in range(n):
            bal = 0
            for j in range(i, n):
                bal += 1 if nums[j] else -1
                if bal == 0:
                    best = max(best, j - i + 1)
        return best
```

## Approach 1: First index of each prefix balance (hash map)
**Idea.** Count 1 as +1 and 0 as −1; equal balances at indices j < i mean `nums[j + 1 .. i]` is balanced. Keep the first index of each balance. Taught on Day 6.

**Why it works.** Invariant: `first[b]` is the smallest index (with −1 for the empty prefix) where the running balance equalled b. For each i, the longest balanced subarray ending at i starts right after `first[bal]`; taking the maximum over i covers every possible end [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def findMaxLength(self, nums: List[int]) -> int:
        first = {0: -1}
        bal = best = 0
        for i, x in enumerate(nums):
            bal += 1 if x else -1
            if bal in first:
                best = max(best, i - first[bal])
            else:
                first[bal] = i
        return best
```

## Approach 2: The same with an array indexed by balance
**Idea.** The balance lies in [−n, n], so a list of size 2n + 1 (offset by n) replaces the dict.

**Why it works.** Same invariant as Approach 1; `-2` marks "not seen yet" since −1 is a real index [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. Avoids hashing; slightly faster in tight loops.

```python
class Solution:
    def findMaxLength(self, nums: List[int]) -> int:
        n = len(nums)
        first = [-2] * (2 * n + 1)
        first[n] = -1
        bal = best = 0
        for i, x in enumerate(nums):
            bal += 1 if x else -1
            j = first[bal + n]
            if j != -2:
                best = max(best, i - j)
            else:
                first[bal + n] = i
        return best
```

## Interview choice
Approach 1 [Likely]. The two points to say aloud are the ±1 transformation and "first occurrence, because we want the longest".
