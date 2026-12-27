# 493. Reverse Pairs: solutions

[LeetCode 493](https://leetcode.com/problems/reverse-pairs/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Every pair.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def reversePairs(self, nums: List[int]) -> int:
        n = len(nums)
        return sum(1 for i in range(n) for j in range(i + 1, n) if nums[i] > 2 * nums[j])
```

## Approach 1: Merge sort with a counting pass
**Idea.** Count cross pairs between sorted halves, then merge. Merge sort is taught on Day 13.

**Why it works.** Each pair (i < j) is counted exactly once, at the merge that separates them. With both halves sorted, the number of right elements r with left > 2r is non-decreasing in left, so one forward pointer counts them all in O(length) [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def reversePairs(self, nums: List[int]) -> int:
        def solve(a):
            if len(a) <= 1:
                return a, 0
            mid = len(a) // 2
            left, cl = solve(a[:mid])
            right, cr = solve(a[mid:])
            cnt, j = cl + cr, 0
            for x in left:
                while j < len(right) and x > 2 * right[j]:
                    j += 1
                cnt += j
            merged, i, k = [], 0, 0
            while i < len(left) and k < len(right):
                if left[i] <= right[k]:
                    merged.append(left[i])
                    i += 1
                else:
                    merged.append(right[k])
                    k += 1
            merged += left[i:] + right[k:]
            return merged, cnt

        return solve(nums)[1]
```

## Approach 2: Fenwick tree over compressed values
**Idea.** Scan left to right; for each x, count earlier values greater than 2x with a Fenwick tree over the sorted distinct values. Fenwick trees are taught on Day 41.

**Why it works.** Invariant: the tree holds counts of nums[0..j − 1]; the number of them greater than 2·nums[j] is (j) minus those ≤ 2·nums[j], found by binary search for the largest compressed value ≤ 2x [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
from bisect import bisect_right

class Solution:
    def reversePairs(self, nums: List[int]) -> int:
        vals = sorted(set(nums))
        m = len(vals)
        tree = [0] * (m + 1)
        total = 0
        for seen, x in enumerate(nums):
            k = bisect_right(vals, 2 * x)          # values <= 2x occupy ranks 1..k
            s, i = 0, k
            while i > 0:
                s += tree[i]
                i -= i & -i
            total += seen - s
            i = bisect_right(vals, x)              # rank of x
            while i <= m:
                tree[i] += 1
                i += i & -i
        return total
```

## Interview choice
Approach 1 [Likely]; separating the counting pass from the merge is the key point.
