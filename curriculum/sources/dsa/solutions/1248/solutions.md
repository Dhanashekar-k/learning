# 1248. Count Number of Nice Subarrays: solutions

[LeetCode 1248](https://leetcode.com/problems/count-number-of-nice-subarrays/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each start, extend and count odd numbers.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def numberOfSubarrays(self, nums: List[int], k: int) -> int:
        n = len(nums)
        total = 0
        for i in range(n):
            odd = 0
            for j in range(i, n):
                odd += nums[j] % 2
                if odd == k:
                    total += 1
                elif odd > k:
                    break
        return total
```

## Approach 1: Prefix odd counts with a map
**Idea.** Count earlier prefixes with `odds − k` odd numbers. Prefix counts are taught on Day 6.

**Why it works.** A subarray `i..j` has `pre[j + 1] − pre[i]` odd numbers; for a fixed end, the valid starts are exactly the earlier prefixes with count `pre[j + 1] − k`, and `{0: 1}` stands for the empty prefix [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def numberOfSubarrays(self, nums: List[int], k: int) -> int:
        count = [0] * (len(nums) + 1)
        count[0] = 1
        odds = total = 0
        for x in nums:
            odds += x & 1
            if odds >= k:
                total += count[odds - k]
            count[odds] += 1
        return total
```

## Approach 2: At most k minus at most k − 1
**Idea.** A shrinking window counts subarrays with at most g odd numbers (each right end adds the window's length); exactly k is the difference of two such counts. Windows are taught on Day 5.

**Why it works.** "At most g odds" is monotone, so the valid starts for a fixed end form a contiguous range of length `r − l + 1`; subtracting the count for g − 1 leaves exactly the subarrays with g odds [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def numberOfSubarrays(self, nums: List[int], k: int) -> int:
        def at_most(g):
            l = odd = res = 0
            for r, x in enumerate(nums):
                odd += x & 1
                while odd > g:
                    odd -= nums[l] & 1
                    l += 1
                res += r - l + 1
            return res

        return at_most(k) - at_most(k - 1)
```

## Approach 3: Gaps around each block of k odd numbers
**Idea.** Record the positions of odd numbers; each block of k consecutive odd positions contributes (evens before it + 1) × (evens after it + 1).

**Why it works.** A nice subarray contains a unique block of k consecutive odd positions and extends only into the even numbers immediately around that block [Certain].

**Complexity.** Time O(n), space O(number of odds) [Certain].

```python
class Solution:
    def numberOfSubarrays(self, nums: List[int], k: int) -> int:
        odd = [-1] + [i for i, x in enumerate(nums) if x & 1] + [len(nums)]
        total = 0
        for i in range(1, len(odd) - k):
            total += (odd[i] - odd[i - 1]) * (odd[i + k] - odd[i + k - 1])
        return total
```

## Interview choice
Approach 1 [Likely]: map parity to 0/1 and reuse Subarray Sum Equals K. Approach 2 is the window version interviewers also accept; name the "at most k minus at most k − 1" trick explicitly.
