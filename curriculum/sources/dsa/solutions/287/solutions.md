# 287. Find the Duplicate Number: solutions

[LeetCode 287](https://leetcode.com/problems/find-the-duplicate-number/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Every solution below leaves `nums` unchanged; the checker verifies that.

## Brute force
**Idea.** Compare every pair.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def findDuplicate(self, nums: List[int]) -> int:
        for i in range(len(nums)):
            for j in range(i + 1, len(nums)):
                if nums[i] == nums[j]:
                    return nums[i]
        return -1
```

## Approach 1: Hash set
**Idea.** Return the first value seen twice. Taught on Day 3.

**Why it works.** The set holds every value seen so far; the first repeat is the duplicate [Certain].

**Complexity.** Time O(n), space O(n): violates the O(1) space requirement [Certain].

```python
class Solution:
    def findDuplicate(self, nums: List[int]) -> int:
        seen = set()
        for x in nums:
            if x in seen:
                return x
            seen.add(x)
        return -1
```

## Approach 2: Binary search on the value with counting
**Idea.** Let `c(x)` be the number of entries at most x. For x below the duplicate d, `c(x) ≤ x`; for x at least d, `c(x) > x`. Binary-search the first x with `c(x) > x`. Taught on Days 10 and 11.

**Why it works.** For x < d all entries ≤ x are distinct values in `[1, x]`, so there are at most x. For x ≥ d, the entries greater than x are distinct values in `(x, n]`, at most n − x of them, so at least x + 1 entries are ≤ x. The predicate is monotone and first true at d [Certain].

**Complexity.** Time O(n log n), space O(1) [Certain].

```python
class Solution:
    def findDuplicate(self, nums: List[int]) -> int:
        lo, hi = 1, len(nums) - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if sum(1 for x in nums if x <= mid) > mid:
                hi = mid
            else:
                lo = mid + 1
        return lo
```

## Approach 3: Floyd's cycle detection on i → nums[i]
**Idea.** Treat each index as a node pointing to `nums[i]`; the walk from 0 enters a cycle at the duplicate. Find it with fast and slow pointers. Taught on Day 12.

**Why it works.** Every value is in `[1, n]`, so the walk never returns to 0 and must eventually cycle. The entrance of the cycle has a predecessor on the tail and one in the cycle, i.e. two indices hold the same value, so the entrance is the duplicate. Floyd's second phase finds the entrance: if the tail has length μ and the cycle length λ, the meeting point is at distance −μ (mod λ) from the entrance, so walking μ more steps from it lands on the entrance, as does walking μ steps from 0 [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def findDuplicate(self, nums: List[int]) -> int:
        slow = fast = 0
        while True:
            slow = nums[slow]
            fast = nums[nums[fast]]
            if slow == fast:
                break
        slow = 0
        while slow != fast:
            slow = nums[slow]
            fast = nums[fast]
        return slow
```

## Approach 4: Bit counting
**Idea.** For each bit position, compare how many entries have that bit set with how many of `1..n` have it set; the duplicate has exactly the bits where the array's count is larger. Bit tricks are taught on Day 36.

**Why it works.** If d appears c ≥ 2 times, the array is `1..n` with a set M of c − 2 values removed and c − 1 extra copies of d added (d itself is not in M). For a bit d has, the array's count exceeds the reference by `(c − 1) − #{m in M with the bit} ≥ (c − 1) − (c − 2) = 1`. For a bit d lacks, the difference is `−#{m in M with the bit} ≤ 0`. So the bit is set in d exactly when the array's count is larger [Certain].

**Complexity.** Time O(n log n), space O(1) [Certain].

```python
class Solution:
    def findDuplicate(self, nums: List[int]) -> int:
        n = len(nums) - 1
        ans = 0
        for b in range(n.bit_length()):
            mask = 1 << b
            have = sum(1 for x in nums if x & mask)
            ref = sum(1 for x in range(1, n + 1) if x & mask)
            if have > ref:
                ans |= mask
        return ans
```

## Interview choice
Approach 3 [Likely], explaining the index-as-pointer graph and why the entrance is the duplicate. If the cycle view does not come, Approach 2 is a correct O(1)-space fallback.
