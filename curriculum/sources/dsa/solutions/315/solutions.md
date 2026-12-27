# 315. Count of Smaller Numbers After Self: solutions

[LeetCode 315](https://leetcode.com/problems/count-of-smaller-numbers-after-self/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Compare with every later element.

**Complexity.** Time O(n^2), space O(n) [Certain].

```python
class Solution:
    def countSmaller(self, nums: List[int]) -> List[int]:
        n = len(nums)
        return [sum(1 for j in range(i + 1, n) if nums[j] < nums[i]) for i in range(n)]
```

## Approach 1: Fenwick tree over values, right to left
**Idea.** Counts of seen values; a prefix sum answers "how many smaller". Taught on Day 41.

**Why it works.** Invariant: before processing i, the tree holds exactly the multiset nums[i + 1..]; prefix(v − 1) counts its elements strictly below v [Certain].

**Complexity.** Time O(n log V), space O(V) with V = 2·10^4 + 1 [Certain].

```python
class Solution:
    def countSmaller(self, nums: List[int]) -> List[int]:
        OFF = 10 ** 4 + 1
        size = 2 * 10 ** 4 + 2
        tree = [0] * (size + 1)
        out = [0] * len(nums)
        for i in range(len(nums) - 1, -1, -1):
            v = nums[i] + OFF
            j, s = v - 1, 0
            while j > 0:
                s += tree[j]
                j -= j & -j
            out[i] = s
            j = v
            while j <= size:
                tree[j] += 1
                j += j & -j
        return out
```

## Approach 2: Merge sort carrying original indices
**Idea.** While merging, each element of the left half gains the number of right-half elements already placed before it (they are smaller and were to its right). Merge sort is taught on Day 13.

**Why it works.** Every pair (i < j) is split exactly once, at the merge where i is in the left half and j in the right; at that moment nums[j] < nums[i] exactly when j's element is emitted before i's (ties emit the left element first, so equal values are not counted) [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def countSmaller(self, nums: List[int]) -> List[int]:
        n = len(nums)
        out = [0] * n
        idx = list(range(n))

        def sort(lo, hi):
            if hi - lo <= 1:
                return
            mid = (lo + hi) // 2
            sort(lo, mid)
            sort(mid, hi)
            merged, i, j = [], lo, mid
            while i < mid or j < hi:
                if j == hi or (i < mid and nums[idx[i]] <= nums[idx[j]]):
                    out[idx[i]] += j - mid
                    merged.append(idx[i])
                    i += 1
                else:
                    merged.append(idx[j])
                    j += 1
            idx[lo:hi] = merged

        sort(0, n)
        return out
```

## Interview choice
Approach 1 [Likely] when values are small; Approach 2 works for any values without compression.
