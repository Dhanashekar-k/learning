# 912. Sort an Array: solutions

[LeetCode 912](https://leetcode.com/problems/sort-an-array/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Insertion sort.

**Complexity.** Time O(n^2), space O(1) beyond the copy [Certain].

```python
class Solution:
    def sortArray(self, nums: List[int]) -> List[int]:
        a = nums[:]
        for i in range(1, len(a)):
            x, j = a[i], i - 1
            while j >= 0 and a[j] > x:
                a[j + 1] = a[j]
                j -= 1
            a[j + 1] = x
        return a
```

## Approach 1: Bottom-up merge sort
**Idea.** Merge sorted runs of width 1, 2, 4, ... using one buffer. Merging is taught on Day 12.

**Why it works.** Invariant: before the pass with width w, every aligned block of w elements is sorted; merging two sorted neighbours yields a sorted block of 2w (the merge argument of Merge Two Sorted Lists). After the pass with w ≥ n the whole array is sorted. Taking from the left run on ties keeps it stable [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def sortArray(self, nums: List[int]) -> List[int]:
        a = nums[:]
        n = len(a)
        buf = [0] * n
        w = 1
        while w < n:
            for lo in range(0, n, 2 * w):
                mid, hi = min(lo + w, n), min(lo + 2 * w, n)
                i, j, k = lo, mid, lo
                while i < mid and j < hi:
                    if a[i] <= a[j]:
                        buf[k] = a[i]; i += 1
                    else:
                        buf[k] = a[j]; j += 1
                    k += 1
                buf[k:hi] = a[i:mid] if i < mid else a[j:hi]
            a, buf = buf, a
            w *= 2
        return a
```

## Approach 2: Top-down merge sort
**Idea.** Sort each half recursively, then merge. Recursion and the sorting lesson are on Day 15.

**Why it works.** By induction on length: both halves come back sorted and the merge combines them [Certain].

**Complexity.** Time O(n log n), space O(n) plus O(log n) recursion depth [Certain].

```python
class Solution:
    def sortArray(self, nums: List[int]) -> List[int]:
        def ms(a):
            if len(a) <= 1:
                return a
            m = len(a) // 2
            left, right = ms(a[:m]), ms(a[m:])
            out, i, j = [], 0, 0
            while i < len(left) and j < len(right):
                if left[i] <= right[j]:
                    out.append(left[i]); i += 1
                else:
                    out.append(right[j]); j += 1
            out.extend(left[i:]); out.extend(right[j:])
            return out
        return ms(nums[:])
```

## Approach 3: Randomised quicksort with a three-way partition
**Idea.** Partition around a random pivot into less, equal and greater (the Sort Colors partition of Day 4), then sort the outer parts; an explicit stack replaces recursion. Quicksort is in the Day 15 sorting lesson.

**Why it works.** After partitioning, every element left of the equal block is smaller than every element in it, and every element right of it is larger, so sorting the two outer parts sorts the whole. The random pivot makes the expected depth O(log n); the equal block handles duplicates in one step [Certain].

**Complexity.** Expected time O(n log n), worst case O(n^2) with vanishing probability; space O(log n) expected for the stack [Certain].

```python
import random

class Solution:
    def sortArray(self, nums: List[int]) -> List[int]:
        a = nums[:]
        stack = [(0, len(a) - 1)]
        while stack:
            lo, hi = stack.pop()
            if lo >= hi:
                continue
            p = a[random.randint(lo, hi)]
            lt, i, gt = lo, lo, hi
            while i <= gt:
                if a[i] < p:
                    a[lt], a[i] = a[i], a[lt]; lt += 1; i += 1
                elif a[i] > p:
                    a[gt], a[i] = a[i], a[gt]; gt -= 1
                else:
                    i += 1
            stack.append((lo, lt - 1))
            stack.append((gt + 1, hi))
        return a
```

## Approach 4: Heap sort
**Idea.** Build a max-heap in place, then repeatedly swap the maximum to the end and sift down. Heaps are taught on Day 18.

**Why it works.** Invariant: `a[:end]` is a max-heap and `a[end:]` holds the largest elements in sorted order; moving the root to position `end − 1` and restoring the heap keeps both [Certain].

**Complexity.** Time O(n log n) in every case, space O(1) extra (in place on the copy) [Certain]. Not stable.

```python
class Solution:
    def sortArray(self, nums: List[int]) -> List[int]:
        a = nums[:]
        n = len(a)

        def sift(i, end):
            while True:
                c = 2 * i + 1
                if c >= end:
                    return
                if c + 1 < end and a[c + 1] > a[c]:
                    c += 1
                if a[c] <= a[i]:
                    return
                a[i], a[c] = a[c], a[i]
                i = c

        for i in range(n // 2 - 1, -1, -1):
            sift(i, n)
        for end in range(n - 1, 0, -1):
            a[0], a[end] = a[end], a[0]
            sift(0, end)
        return a
```

## Approach 5: Counting sort over the value range
**Idea.** Values lie in [−5·10^4, 5·10^4], so count each value (offset by 5·10^4) and write them out in order. Counting is taught on Day 3.

**Why it works.** The sorted output is fully determined by how many times each value occurs [Certain].

**Complexity.** Time O(n + R) with R = 10^5 + 1, space O(R) [Certain]. Fastest here, but only because the range is small.

```python
class Solution:
    def sortArray(self, nums: List[int]) -> List[int]:
        OFF = 50000
        cnt = [0] * (2 * OFF + 1)
        for x in nums:
            cnt[x + OFF] += 1
        out = []
        for v, c in enumerate(cnt):
            if c:
                out.extend([v - OFF] * c)
        return out
```

## Interview choice
Merge sort (Approach 1 or 2) [Likely]: guaranteed O(n log n), stable, and easy to prove. Mention quicksort's expected bound and why the pivot must be random with a three-way split, heap sort for O(1) extra space, and counting sort when the value range is small.
