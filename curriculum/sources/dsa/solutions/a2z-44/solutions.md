# Find missing number: solutions

[Find missing number (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/find-missing-number?category=logic-building&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Membership scan for each candidate.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def missingNumber(self, nums: List[int]) -> int:
        for v in range(len(nums) + 1):
            if v not in nums:
                return v
        return -1
```

## Approach 1: Sum identity
**Idea.** Expected sum minus actual sum.

**Why it works.** Every value of 0..n except the missing one appears once, so the difference of sums is that value [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def missingNumber(self, nums: List[int]) -> int:
        n = len(nums)
        return n * (n + 1) // 2 - sum(nums)
```

## Approach 2: Hash set
**Idea.** Put values in a set and look for the absent one. Sets are taught on Day 3.

**Why it works.** Membership in a set is O(1) on average [Certain].

**Complexity.** Time O(n), space O(n) [Certain].

```python
class Solution:
    def missingNumber(self, nums: List[int]) -> int:
        seen = set(nums)
        for v in range(len(nums) + 1):
            if v not in seen:
                return v
        return -1
```

## Interview choice
Approach 1 [Likely]; XOR of indices and values (Day 36) is the overflow-safe variant in fixed-width languages.
