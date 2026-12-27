# 2104. Sum of Subarray Ranges: solutions

[LeetCode 2104](https://leetcode.com/problems/sum-of-subarray-ranges/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every subarray from scratch.

**Complexity.** Time O(n^3), space O(1) [Certain].

```python
class Solution:
    def subArrayRanges(self, nums: List[int]) -> int:
        n = len(nums)
        return sum(max(nums[i:j + 1]) - min(nums[i:j + 1]) for i in range(n) for j in range(i, n))
```

## Approach 1: Extend each start with running max and min
**Idea.** Fix the start, grow the end, update max and min in O(1).

**Why it works.** max and min of nums[i..j+1] follow from those of nums[i..j] and nums[j+1] [Certain].

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def subArrayRanges(self, nums: List[int]) -> int:
        n, total = len(nums), 0
        for i in range(n):
            hi = lo = nums[i]
            for j in range(i + 1, n):
                v = nums[j]
                if v > hi:
                    hi = v
                elif v < lo:
                    lo = v
                total += hi - lo
        return total
```

## Approach 2: Monotonic-stack contribution counting
**Idea.** Σ max − Σ min, each computed by counting how many subarrays an element is the designated extreme of. Monotonic stacks are taught on Day 9.

**Why it works.** Give each subarray one designated maximum, its rightmost maximum. Element i is designated for [l, r] exactly when l lies after the previous index holding a value > nums[i] and r lies before the next index holding a value ≥ nums[i]. In the pass below the stack stays strictly decreasing, so when index j pops i (a[j] ≥ a[i]) j is that next index, and the element left under i is that previous index; left · right therefore counts exactly the subarrays where i is designated [Certain]. The min sum is the same computation on negated values.

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def subArrayRanges(self, nums: List[int]) -> int:
        def sum_of_max(a):
            n, total, stack = len(a), 0, []
            for j in range(n + 1):
                while stack and (j == n or a[stack[-1]] <= a[j]):
                    i = stack.pop()
                    left = i - (stack[-1] if stack else -1)
                    right = j - i
                    total += a[i] * left * right
                stack.append(j)
            return total

        return sum_of_max(nums) + sum_of_max([-x for x in nums])
```

## Interview choice
Approach 1 for n ≤ 1000; offer Approach 2 when asked for O(n) [Likely].
