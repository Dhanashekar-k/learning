# 167. Two Sum II - Input Array Is Sorted: solutions

[LeetCode 167](https://leetcode.com/problems/two-sum-ii-input-array-is-sorted/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Check every pair; stop the inner loop once the sum exceeds the target (sorted input).

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def twoSum(self, numbers: List[int], target: int) -> List[int]:
        n = len(numbers)
        for i in range(n):
            for j in range(i + 1, n):
                s = numbers[i] + numbers[j]
                if s == target:
                    return [i + 1, j + 1]
                if s > target:
                    break
        return []
```

## Approach 1: Converging two pointers
**Idea.** Start at both ends; move the left pointer up when the sum is too small and the right pointer down when it is too large. Taught on Day 4.

**Why it works.** Invariant: if the answer is `(p, q)`, then `lo ≤ p` and `q ≤ hi`. When the sum is too small, `numbers[lo] + numbers[k] ≤ numbers[lo] + numbers[hi] < target` for every `k ≤ hi`, so `lo` is in no valid pair within range and can be dropped; symmetrically when it is too large. Each step drops one index, so the loop ends at the answer [Certain].

**Complexity.** Time O(n), space O(1) [Certain].

```python
class Solution:
    def twoSum(self, numbers: List[int], target: int) -> List[int]:
        lo, hi = 0, len(numbers) - 1
        while lo < hi:
            s = numbers[lo] + numbers[hi]
            if s == target:
                return [lo + 1, hi + 1]
            if s < target:
                lo += 1
            else:
                hi -= 1
        return []
```

## Approach 2: Binary search for each complement
**Idea.** For each `i`, binary-search `target − numbers[i]` in `numbers[i + 1:]` (by index bounds, without slicing). Binary search is taught on Day 10.

**Why it works.** The array is sorted, so the leftmost position of the complement to the right of `i` is found in O(log n), and some `i` (the answer's first index) finds its partner [Certain].

**Complexity.** Time O(n log n), space O(1) [Certain]. Useful when you need the partner of only a few elements, or when the array is huge and the target varies per query.

```python
from bisect import bisect_left

class Solution:
    def twoSum(self, numbers: List[int], target: int) -> List[int]:
        n = len(numbers)
        for i in range(n - 1):
            need = target - numbers[i]
            j = bisect_left(numbers, need, i + 1, n)
            if j < n and numbers[j] == need:
                return [i + 1, j + 1]
        return []
```

## Approach 3: Hash map (ignores the space rule)
**Idea.** The Two Sum dictionary method. It is correct and O(n) but uses O(n) extra memory, which the statement forbids.

**Why it works.** Invariant: before index `j`, the map holds every earlier value with an index; the answer's second index finds its partner [Certain].

**Complexity.** Time O(n), space O(n) [Certain]. Shown so you can say why it is the wrong answer here.

```python
class Solution:
    def twoSum(self, numbers: List[int], target: int) -> List[int]:
        seen = {}
        for j, x in enumerate(numbers):
            if target - x in seen:
                return [seen[target - x] + 1, j + 1]
            seen.setdefault(x, j)
        return []
```

## Interview choice
Approach 1 [Likely]: O(n) time, O(1) space, and the discard argument is the core two-pointer proof. Mention Approach 3 only to explain why the sorted input makes it unnecessary.
