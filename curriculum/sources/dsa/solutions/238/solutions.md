# 238. Product of Array Except Self: solutions

[LeetCode 238](https://leetcode.com/problems/product-of-array-except-self/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each index, multiply all the others.

**Complexity.** Time O(n^2), space O(1) besides the output [Certain].

```python
class Solution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        n = len(nums)
        res = []
        for i in range(n):
            p = 1
            for j in range(n):
                if j != i:
                    p *= nums[j]
            res.append(p)
        return res
```

## Approach 1: Prefix and suffix product arrays
**Idea.** `left[i]` = product of `nums[:i]`, `right[i]` = product of `nums[i + 1:]`; the answer is their product. Prefix accumulation is taught on Day 6.

**Why it works.** The elements other than `nums[i]` are exactly those left of i and those right of i, and multiplication is associative [Certain].

**Complexity.** Time O(n), space O(n) for the two arrays [Certain].

```python
class Solution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        n = len(nums)
        left, right = [1] * n, [1] * n
        for i in range(1, n):
            left[i] = left[i - 1] * nums[i - 1]
        for i in range(n - 2, -1, -1):
            right[i] = right[i + 1] * nums[i + 1]
        return [left[i] * right[i] for i in range(n)]
```

## Approach 2: Output array plus a running suffix (O(1) extra space)
**Idea.** Store the prefix products directly in the output, then multiply in a running suffix product from the right.

**Why it works.** Invariant: after the first sweep `answer[i]` = product of `nums[:i]`; during the second sweep, `suffix` = product of `nums[i + 1:]` when position i is processed, so `answer[i] *= suffix` completes it [Certain].

**Complexity.** Time O(n), extra space O(1) beyond the output, which the follow-up does not count [Certain].

```python
class Solution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        n = len(nums)
        answer = [1] * n
        prefix = 1
        for i in range(n):
            answer[i] = prefix
            prefix *= nums[i]
        suffix = 1
        for i in range(n - 1, -1, -1):
            answer[i] *= suffix
            suffix *= nums[i]
        return answer
```

## Approach 3: Division with zero counting (not allowed here)
**Idea.** Multiply the non-zero elements and count zeros: with two or more zeros every answer is 0; with one zero only that position gets the product of the rest; with none, `total // nums[i]`. Shown because interviewers often ask why division is a bad idea.

**Why it works.** The case split covers every way a zero can appear; without zeros, exact integer division undoes one factor [Certain].

**Complexity.** Time O(n), space O(1) beyond the output [Certain]. Breaks the statement's rule, and in fixed-width languages the full product can overflow even when every answer fits.

```python
class Solution:
    def productExceptSelf(self, nums: List[int]) -> List[int]:
        zeros = nums.count(0)
        prod = 1
        for x in nums:
            if x:
                prod *= x
        if zeros >= 2:
            return [0] * len(nums)
        if zeros == 1:
            return [prod if x == 0 else 0 for x in nums]
        return [prod // x for x in nums]
```

## Interview choice
Approach 2 [Likely]: it answers both the main question and the O(1)-space follow-up. Describe Approach 1 first in one sentence (left products times right products), then fold the left array into the output.
