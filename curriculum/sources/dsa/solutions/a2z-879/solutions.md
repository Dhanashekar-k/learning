# Check if there exists a subsequence with sum K: solutions

[Check if there exists a subsequence with sum K (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/check-if-there-exists-a-subsequence-with-sum-k?category=subsequence-pattern-problems&source=strivers-a2z-dsa-sheet) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** All subsets.

**Complexity.** Time O(2^n · n), space O(n) [Certain].

```python
class Solution:
    def checkSubsequenceSum(self, nums: List[int], k: int) -> bool:
        n = len(nums)
        return any(sum(nums[i] for i in range(n) if m >> i & 1) == k for m in range(1, 1 << n))
```

## Approach 1: Take-or-skip with pruning
**Idea.** Backtracking on the running sum. Taught on Day 19.

**Why it works.** Every subset is one path of take/skip choices; with positive values a sum above k can only grow, so pruning loses nothing [Certain].

**Complexity.** Time O(2^n) worst case, space O(n) [Certain].

```python
class Solution:
    def checkSubsequenceSum(self, nums: List[int], k: int) -> bool:
        def go(i, s):
            if s == k:
                return True
            if s > k or i == len(nums):
                return False
            return go(i + 1, s + nums[i]) or go(i + 1, s)
        return go(0, 0)
```

## Approach 2: Reachable-sum bitset
**Idea.** Bit s of reach means some subsequence sums to s. Subset-sum DP is taught on Day 31.

**Why it works.** Shifting the set of reachable sums by x and OR-ing adds x to every existing subsequence, so after all elements the bitset holds exactly the achievable sums [Certain].

**Complexity.** Time O(n · k / word size), space O(k) [Certain].

```python
class Solution:
    def checkSubsequenceSum(self, nums: List[int], k: int) -> bool:
        reach, mask = 1, (1 << (k + 1)) - 1
        for x in nums:
            reach = (reach | (reach << x)) & mask
        return bool(reach >> k & 1)
```

## Interview choice
Approach 1 to show backtracking; Approach 2 when k is small [Likely].
