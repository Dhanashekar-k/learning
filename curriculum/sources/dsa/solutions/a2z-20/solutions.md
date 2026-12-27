# Count Inversions: solutions

[Count Inversions (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/inversion-of-array-1587115620/1) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference; [Unclear] = not checked against the source.

## Brute force
**Idea.** Every pair.

**Complexity.** Time O(n^2), space O(1) [Certain].

```python
class Solution:
    def inversionCount(self, arr: List[int]) -> int:
        n = len(arr)
        return sum(1 for i in range(n) for j in range(i + 1, n) if arr[i] > arr[j])
```

## Approach 1: Merge sort with cross counts
**Idea.** Count while merging. Taught on Day 13.

**Why it works.** Inversions split into those inside each half (counted recursively) and those across the halves; a cross pair (l, r) with l > r is counted exactly once, when r is taken while l is still in the left half [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def inversionCount(self, arr: List[int]) -> int:
        def sort(a):
            if len(a) <= 1:
                return a, 0
            mid = len(a) // 2
            left, x = sort(a[:mid])
            right, y = sort(a[mid:])
            out, i, j, c = [], 0, 0, x + y
            while i < len(left) and j < len(right):
                if left[i] <= right[j]:
                    out.append(left[i])
                    i += 1
                else:
                    out.append(right[j])
                    c += len(left) - i
                    j += 1
            out.extend(left[i:])
            out.extend(right[j:])
            return out, c
        return sort(arr)[1]
```

## Approach 2: Fenwick tree over value ranks
**Idea.** Scan left to right; for each value count earlier values greater than it. Fenwick trees are taught on Day 41.

**Why it works.** The number of earlier elements greater than x is (elements so far) minus (earlier elements ≤ x), which a Fenwick tree over ranks answers in O(log n) [Certain].

**Complexity.** Time O(n log n), space O(n) [Certain].

```python
class Solution:
    def inversionCount(self, arr: List[int]) -> int:
        rank = {v: i + 1 for i, v in enumerate(sorted(set(arr)))}
        m = len(rank)
        tree = [0] * (m + 1)
        total = 0
        for k, x in enumerate(arr):
            r = rank[x]
            i, le = r, 0
            while i > 0:
                le += tree[i]
                i -= i & -i
            total += k - le
            i = r
            while i <= m:
                tree[i] += 1
                i += i & -i
        return total
```

## Interview choice
Approach 1 [Likely]; it is the standard interview answer.
