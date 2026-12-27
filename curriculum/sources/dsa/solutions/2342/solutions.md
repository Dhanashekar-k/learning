# 2342. Max Sum of a Pair With Equal Sum of Digits: solutions

[LeetCode 2342](https://leetcode.com/problems/max-sum-of-a-pair-with-equal-sum-of-digits/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Try every pair.

**Complexity.** Time O(n^2 · d), space O(1) [Certain].

```python
class Solution:
    def maximumSum(self, nums: List[int]) -> int:
        def ds(x):
            return sum(map(int, str(x)))

        ans = -1
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if ds(nums[i]) == ds(nums[j]):
                    ans = max(ans, nums[i] + nums[j])
        return ans
```

## Approach 1: One pass, best value per digit sum
**Idea.** Keep the largest value seen for each digit sum; pair each new number with it. Hash maps are taught on Day 3.

**Why it works.** For the best pair (i < j) in a group, when j is processed `best[s]` is at least `nums[i]`, so the answer offered is at least the optimum; every offered value is a real pair [Certain].

**Complexity.** Time O(n · d), space O(1) in practice (at most 82 keys) [Certain].

```python
class Solution:
    def maximumSum(self, nums: List[int]) -> int:
        best, ans = {}, -1
        for x in nums:
            s, y = 0, x
            while y:
                s += y % 10
                y //= 10
            if s in best:
                ans = max(ans, best[s] + x)
                if x > best[s]:
                    best[s] = x
            else:
                best[s] = x
        return ans
```

## Approach 2: Top two per group
**Idea.** Keep the two largest values for each digit sum; the answer is the best sum of a group's top two.

**Why it works.** The best pair in a group is its two largest values, since replacing either element by a larger one in the group only increases the sum [Certain].

**Complexity.** Time O(n · d), space O(1) in practice [Certain]. Equivalent to Approach 1; useful when the question asks for the pair itself.

```python
class Solution:
    def maximumSum(self, nums: List[int]) -> int:
        top = {}
        for x in nums:
            s = sum(map(int, str(x)))
            a, b = top.get(s, (0, 0))
            if x > a:
                a, b = x, a
            elif x > b:
                b = x
            top[s] = (a, b)
        return max((a + b for a, b in top.values() if b), default=-1)
```

## Interview choice
Approach 1 [Likely]. Note that digit sums are bounded by 81, so the map is tiny.
