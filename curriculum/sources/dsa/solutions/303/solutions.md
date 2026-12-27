# 303. Range Sum Query - Immutable: solutions

[LeetCode 303](https://leetcode.com/problems/range-sum-query-immutable/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Keep the array and sum each requested range.

**Complexity.** Time O(1) to build, O(n) per query; space O(n) [Certain].

```python
class NumArray:
    def __init__(self, nums: List[int]):
        self.nums = nums

    def sumRange(self, left: int, right: int) -> int:
        total = 0
        for i in range(left, right + 1):
            total += self.nums[i]
        return total
```

## Approach 1: Prefix sums
**Idea.** Precompute `pre[i]`, the sum of the first i elements; each query is a subtraction. Taught on Day 6.

**Why it works.** `pre[right + 1]` is the sum of `nums[0..right]` and `pre[left]` the sum of `nums[0..left − 1]`; their difference is exactly `nums[left..right]`. Starting with `pre[0] = 0` makes `left = 0` work without a special case [Certain].

**Complexity.** Time O(n) to build, O(1) per query; space O(n) [Certain].

```python
class NumArray:
    def __init__(self, nums: List[int]):
        self.pre = [0]
        for x in nums:
            self.pre.append(self.pre[-1] + x)

    def sumRange(self, left: int, right: int) -> int:
        return self.pre[right + 1] - self.pre[left]
```

## Interview choice
Approach 1 [Likely]. The expected follow-up is "what if values can change?" (LeetCode 307): prefix sums then cost O(n) per update, and the answer is a Fenwick tree or segment tree with O(log n) updates and queries (Day 41).
