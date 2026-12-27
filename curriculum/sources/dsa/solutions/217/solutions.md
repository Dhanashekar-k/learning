# 217. Contains Duplicate: solutions

[LeetCode 217](https://leetcode.com/problems/contains-duplicate/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Compare every pair of positions.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def containsDuplicate(self, nums: List[int]) -> bool:
        n = len(nums)
        for i in range(n):
            for j in range(i + 1, n):
                if nums[i] == nums[j]:
                    return True
        return False
```

## Approach 1: Hash set with early exit
**Idea.** Walk once, keeping a set of values already seen; the first value already in the set is a duplicate. Python's `set` and its O(1) average membership are covered on Days 1 and 2.

**Why it works.** Invariant: before index `i`, `seen` is exactly the set of `nums[:i]`. If a value repeats, its second occurrence finds the first in `seen`; if none repeats, no lookup succeeds [Certain].

**Complexity.** Time O(n) on average, space O(n) [Certain]. The one-liner `len(set(nums)) < len(nums)` has the same cost but cannot stop early.

```python
class Solution:
    def containsDuplicate(self, nums: List[int]) -> bool:
        seen = set()
        for x in nums:
            if x in seen:
                return True
            seen.add(x)
        return False
```

## Approach 2: Sort, then compare neighbours
**Idea.** After sorting, equal values are adjacent, so one comparison per neighbouring pair finds any duplicate. Python's `sorted` is covered on Day 1; sorting as a technique on Day 13.

**Why it works.** In sorted order, all copies of a value form one contiguous run; a run of length two or more contains an adjacent equal pair [Certain].

**Complexity.** Time O(n log n), space O(n) for the sorted copy (O(1) extra if you may sort the input in place, ignoring the sort's own buffer) [Certain]. Useful when memory for a hash set is the constraint.

```python
class Solution:
    def containsDuplicate(self, nums: List[int]) -> bool:
        a = sorted(nums)
        return any(a[i] == a[i + 1] for i in range(len(a) - 1))
```

## Interview choice
Approach 1 [Likely]: linear, short, and it stops at the first repeat. If the interviewer restricts memory, switch to Approach 2 and say that sorting in place trades O(n) memory for O(n log n) time and changes the input.
