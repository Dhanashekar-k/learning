# Majority Element-II: solutions

[Majority Element II (LeetCode 229, Striver A2Z item)](https://leetcode.com/problems/majority-element-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Output order does not matter; the checker sorts it.

## Brute force
**Idea.** list.count for every distinct value.

**Complexity.** Time O(n · d), space O(d) [Certain].

```python
class Solution:
    def majorityElement(self, nums: List[int]) -> List[int]:
        return [v for v in set(nums) if nums.count(v) > len(nums) // 3]
```

## Approach 1: Frequency map
**Idea.** Count once. Counting is taught on Day 3.

**Why it works.** The map holds exact counts, so the filter is exact [Certain].

**Complexity.** Time O(n), space O(d) [Certain].

```python
class Solution:
    def majorityElement(self, nums: List[int]) -> List[int]:
        freq = {}
        for x in nums:
            freq[x] = freq.get(x, 0) + 1
        return [v for v, c in freq.items() if c > len(nums) // 3]
```

## Approach 2: Two-candidate voting (Boyer-Moore extension)
**Idea.** Keep two candidates with counters; a third distinct value cancels one vote from each; verify the survivors with a second pass. This voting idea is not part of the course plan.

**Why it works.** Each cancellation removes three distinct values, which can happen at most n/3 times, so any value with more than n/3 occurrences survives as a candidate; the second pass removes false candidates [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def majorityElement(self, nums: List[int]) -> List[int]:
        c1, c2, n1, n2 = None, None, 0, 0
        for x in nums:
            if x == c1:
                n1 += 1
            elif x == c2:
                n2 += 1
            elif n1 == 0:
                c1, n1 = x, 1
            elif n2 == 0:
                c2, n2 = x, 1
            else:
                n1 -= 1
                n2 -= 1
        return [c for c in (c1, c2) if c is not None and nums.count(c) > len(nums) // 3]
```

## Interview choice
Approach 1 for clarity; Approach 2 when O(1) space is asked [Likely].
