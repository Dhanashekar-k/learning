# 1. Two Sum: solutions

[LeetCode 1](https://leetcode.com/problems/two-sum/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Check every pair of indices `i < j`.

**Complexity.** Time O(n^2), space O(1) [Certain]. About 5·10^7 pair checks at n = 10^4: correct but too slow to rely on [Likely].

```python
class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        n = len(nums)
        for i in range(n):
            for j in range(i + 1, n):
                if nums[i] + nums[j] == target:
                    return [i, j]
        return []
```

## Approach 1: One-pass hash map (complement lookup)
**Idea.** Walk once; for each `x` ask a dict whether `target - x` was seen earlier, then record `x`. Taught on Day 3 (Python's `dict` from Day 1).

**Why it works.** Invariant: before index `i` is processed, `seen` maps every value among `nums[0..i-1]` to an index where it occurs. If the answer pair is `(p, q)` with `p < q`, then at `i = q` the value `nums[p]` is in `seen`, so the lookup succeeds; looking up before inserting means an element can never match itself [Certain].

**Complexity.** Time O(n) on average (dict operations are O(1) average), space O(n) [Certain].

```python
class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        seen = {}                       # value -> index, for elements before i
        for i, x in enumerate(nums):
            j = seen.get(target - x)
            if j is not None:
                return [j, i]
            seen[x] = i
        return []
```

## Approach 2: Sort the indices, then two pointers
**Idea.** Sort the indices by value (keeping the original positions), then converge from both ends: a sum that is too small can only grow by moving the left pointer right, a sum that is too large can only shrink by moving the right pointer left. Two pointers are taught on Day 4.

**Why it works.** Invariant: if a valid pair exists, both of its positions lie within `[lo, hi]` of the sorted order. When `value[lo] + value[hi] < target`, `lo` cannot pair with anything at or left of `hi` (all those sums are at most this one), so discarding `lo` keeps the invariant; symmetric for `hi` [Certain].

**Complexity.** Time O(n log n) for the sort, space O(n) for the index list [Certain]. Worth knowing because it is the only option when the follow-up asks for all pairs in sorted data or for O(1) extra space on already-sorted input (LeetCode 167).

```python
class Solution:
    def twoSum(self, nums: List[int], target: int) -> List[int]:
        order = sorted(range(len(nums)), key=nums.__getitem__)
        lo, hi = 0, len(order) - 1
        while lo < hi:
            s = nums[order[lo]] + nums[order[hi]]
            if s == target:
                return sorted([order[lo], order[hi]])
            if s < target:
                lo += 1
            else:
                hi -= 1
        return []
```

## Interview choice
Present Approach 1 [Likely]. It is the expected O(n) answer, it is five lines, and the one subtle point (look up before inserting) is exactly what an interviewer probes. Mention Approach 2 when asked "what if you could not use extra memory?" or "what if the input were sorted?", and say why it needs index pairs here.
