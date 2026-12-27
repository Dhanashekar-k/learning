# Maximum Consecutive Ones: solutions

[Maximum Consecutive Ones (LeetCode 485, Striver A2Z item)](https://leetcode.com/problems/max-consecutive-ones/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Extend from every start.

**Complexity.** Time O(n^2) worst case, space O(1) [Certain].

```python
class Solution:
    def findMaxConsecutiveOnes(self, nums: List[int]) -> int:
        best = 0
        for i in range(len(nums)):
            j = i
            while j < len(nums) and nums[j] == 1:
                j += 1
            best = max(best, j - i)
        return best
```

## Approach 1: Current run counter
**Idea.** Count the run ending here; reset at zeros.

**Why it works.** cur is exactly the run length ending at each index, and every run's full length is reached at its last 1, where best records it [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def findMaxConsecutiveOnes(self, nums: List[int]) -> int:
        cur = best = 0
        for x in nums:
            cur = cur + 1 if x == 1 else 0
            if cur > best:
                best = cur
        return best
```

## Interview choice
Approach 1 [Likely].
