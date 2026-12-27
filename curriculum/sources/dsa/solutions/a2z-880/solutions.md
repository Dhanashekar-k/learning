# Count all subsequences with sum K: solutions

[Count all subsequences with sum K (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/count-all-subsequences-with-sum-k?category=subsequence-pattern-problems&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** All subsets.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def countSubsequenceWithTargetSum(self, nums: List[int], k: int) -> int:
        n = len(nums)
        return sum(1 for m in range(1, 1 << n) if sum(nums[i] for i in range(n) if m >> i & 1) == k)
```

## Approach 1: Take-or-skip counting recursion with pruning
**Idea.** Count paths that reach k. Taught on Day 19.

**Why it works.** Each subset is one path; positive values make sums above k dead ends [Certain].

**Complexity.** Time O(2^n) worst case, space O(n) [Certain].

```python
class Solution:
    def countSubsequenceWithTargetSum(self, nums: List[int], k: int) -> int:
        def go(i, s):
            if s > k:
                return 0
            if i == len(nums):
                return 1 if s == k else 0
            return go(i + 1, s + nums[i]) + go(i + 1, s)
        return go(0, 0)
```

## Approach 2: Counting DP over sums
**Idea.** ways[s] per prefix, updated downward. Taught on Day 31.

**Why it works.** Each subset of the prefix plus x either excludes x (counted in ways[s]) or includes it (counted in ways[s − x] before the update); iterating s downward keeps the old values [Certain].

**Complexity.** Time O(n · k), space O(k) [Certain].

```python
class Solution:
    def countSubsequenceWithTargetSum(self, nums: List[int], k: int) -> int:
        ways = [1] + [0] * k
        for x in nums:
            for s in range(k, x - 1, -1):
                ways[s] += ways[s - x]
        return ways[k]
```

## Interview choice
Approach 2 when k is moderate; Approach 1 to show the decision tree [Likely].
