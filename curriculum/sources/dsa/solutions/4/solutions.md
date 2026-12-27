# 4. Median of Two Sorted Arrays: solutions

[LeetCode 4](https://leetcode.com/problems/median-of-two-sorted-arrays/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Merge both lists, then read the middle.

**Complexity.** Time O(m + n), space O(m + n) [Certain].

```python
class Solution:
    def findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float:
        a, i, j = [], 0, 0
        while i < len(nums1) or j < len(nums2):
            if j == len(nums2) or (i < len(nums1) and nums1[i] <= nums2[j]):
                a.append(nums1[i]); i += 1
            else:
                a.append(nums2[j]); j += 1
        t = len(a)
        return float(a[t // 2]) if t % 2 else (a[t // 2 - 1] + a[t // 2]) / 2
```

## Approach 1: Walk to the middle without storing
**Idea.** The same merge, but only advance (m + n) // 2 + 1 steps, remembering the last two values.

**Why it works.** The merge produces values in sorted order, so the values at positions (t − 1) // 2 and t // 2 of the merge are the middle ones [Certain].

**Complexity.** Time O(m + n), space O(1) [Certain].

```python
class Solution:
    def findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float:
        t = len(nums1) + len(nums2)
        i = j = 0
        prev = cur = 0
        for _ in range(t // 2 + 1):
            prev = cur
            if j == len(nums2) or (i < len(nums1) and nums1[i] <= nums2[j]):
                cur = nums1[i]; i += 1
            else:
                cur = nums2[j]; j += 1
        return float(cur) if t % 2 else (prev + cur) / 2
```

## Approach 2: Binary search on the cut of the shorter array
**Idea.** Choose how many elements of the shorter array go into the left half; the rest of the left half comes from the other array. Binary-search that count until both cross conditions hold. Taught on Days 10 and 11.

**Why it works.** A cut (i from A, j = half − i from B) puts exactly `half` elements on the left. It is the median split exactly when `A[i − 1] ≤ B[j]` and `B[j − 1] ≤ A[i]`. If `A[i − 1] > B[j]`, any cut with i or more is wrong too (A's left side only grows), so the answer is left of i; symmetrically for the other condition. The search space has len(A) + 1 cuts [Certain].

**Complexity.** Time O(log min(m, n)), space O(1) [Certain].

```python
class Solution:
    def findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float:
        A, B = (nums1, nums2) if len(nums1) <= len(nums2) else (nums2, nums1)
        m, n = len(A), len(B)
        half = (m + n + 1) // 2
        lo, hi = 0, m
        INF = float("inf")
        while True:
            i = (lo + hi) // 2
            j = half - i
            a_left = A[i - 1] if i > 0 else -INF
            a_right = A[i] if i < m else INF
            b_left = B[j - 1] if j > 0 else -INF
            b_right = B[j] if j < n else INF
            if a_left > b_right:
                hi = i - 1
            elif b_left > a_right:
                lo = i + 1
            else:
                left_max = max(a_left, b_left)
                if (m + n) % 2:
                    return float(left_max)
                return (left_max + min(a_right, b_right)) / 2
```

## Approach 3: k-th smallest by discarding halves
**Idea.** To find the k-th smallest, compare the (k/2)-th elements of both arrays; the smaller side's first k/2 elements cannot contain the k-th, so discard them and look for the (k − k/2)-th. The median is one or two such queries.

**Why it works.** If `A[k/2 − 1] ≤ B[k/2 − 1]`, at most k − 2 elements of the union are smaller than `A[k/2 − 1]`, so none of A's first k/2 elements is the k-th smallest; discarding them keeps it [Certain].

**Complexity.** Time O(log(m + n)), space O(1) with the iterative form [Certain]. It generalises to any order statistic, not just the median.

```python
class Solution:
    def findMedianSortedArrays(self, nums1: List[int], nums2: List[int]) -> float:
        def kth(k):
            i = j = 0
            while True:
                if i == len(nums1):
                    return nums2[j + k - 1]
                if j == len(nums2):
                    return nums1[i + k - 1]
                if k == 1:
                    return min(nums1[i], nums2[j])
                step = k // 2
                ni = min(i + step, len(nums1)) - 1
                nj = min(j + step, len(nums2)) - 1
                if nums1[ni] <= nums2[nj]:
                    k -= ni - i + 1
                    i = ni + 1
                else:
                    k -= nj - j + 1
                    j = nj + 1

        t = len(nums1) + len(nums2)
        if t % 2:
            return float(kth(t // 2 + 1))
        return (kth(t // 2) + kth(t // 2 + 1)) / 2
```

## Interview choice
Approach 2 [Likely] for the O(log min) requirement; draw the cut and state the two cross conditions before coding. Approach 3 is the alternative many find easier to reason about. Mention Approach 1 as the linear baseline.
