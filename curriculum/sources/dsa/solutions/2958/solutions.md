# 2958. Length of Longest Subarray With at Most K Frequency: solutions

[LeetCode 2958](https://leetcode.com/problems/length-of-longest-subarray-with-at-most-k-frequency/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every start, extended until a value exceeds k.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
from collections import Counter

class Solution:
    def maxSubarrayLength(self, nums: List[int], k: int) -> int:
        best = 0
        for i in range(len(nums)):
            cnt = Counter()
            for j in range(i, len(nums)):
                cnt[nums[j]] += 1
                if cnt[nums[j]] > k:
                    break
                best = max(best, j - i + 1)
        return best
```

## Approach 1: Shrinking sliding window
**Idea.** Two pointers with a counter. Sliding windows are taught on Day 5.

**Why it works.** Only the newly added value can push a count above k. If [lo, hi] is invalid, every window [lo', hi] with lo' ≤ lo is invalid too, so the best start for hi is reached by moving lo right; and it never needs to move back for later ends [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import defaultdict

class Solution:
    def maxSubarrayLength(self, nums: List[int], k: int) -> int:
        cnt = defaultdict(int)
        lo = best = 0
        for hi, x in enumerate(nums):
            cnt[x] += 1
            while cnt[x] > k:
                cnt[nums[lo]] -= 1
                lo += 1
            if hi - lo + 1 > best:
                best = hi - lo + 1
        return best
```

## Approach 2: Non-shrinking window
**Idea.** Keep the window size equal to the best found; on a violation slide it by one instead of shrinking; count how many values are over k.

**Why it works.** The window never gets smaller than the best valid length so far; it grows only when the window is valid after adding the new element, so its final size is the longest valid length [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
from collections import defaultdict

class Solution:
    def maxSubarrayLength(self, nums: List[int], k: int) -> int:
        cnt = defaultdict(int)
        over = lo = 0
        for x in nums:
            cnt[x] += 1
            if cnt[x] == k + 1:
                over += 1
            if over:
                y = nums[lo]
                cnt[y] -= 1
                if cnt[y] == k:
                    over -= 1
                lo += 1
        return len(nums) - lo
```

## Interview choice
Approach 1 [Likely]; it is the standard window template.
