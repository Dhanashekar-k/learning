# Coverage lesson: sorting algorithms from their invariants

*New (Dec 2026). Covers Striver A2Z step 2 (selection, bubble, insertion, merge and quick sort) and the array FAQ "count inversions". Heap sort is in the Day 18 coverage lesson. Attempt each "Before you read" box first.*

You will rarely need to write a sort in an interview, but you are often asked to: implement merge sort or quicksort, adapt one (count inversions, quickselect for the k-th element), or explain why one is stable or why quicksort can be quadratic. Each algorithm is one invariant.

## 1. The three simple sorts

> **Before you read.** For each of selection, insertion and bubble sort, write the sentence that is true about the array after the i-th pass of the outer loop.

| Sort | Invariant after pass i | Comparisons | Stable | Best case |
|---|---|---|---|---|
| Selection | `a[:i]` holds the i smallest elements, in order | Always n(n-1)/2 | No (the long-distance swap can jump over an equal element) | O(n^2) |
| Insertion | `a[:i]` is the original first i elements, sorted | O(n + inversions) | Yes | O(n) on sorted input |
| Bubble | the last i positions hold the i largest elements, in order | O(n^2), O(n) with an early exit when a pass makes no swap | Yes | O(n) with the early exit |

```python
def selection_sort(a):
    for i in range(len(a)):
        m = min(range(i, len(a)), key=a.__getitem__)
        a[i], a[m] = a[m], a[i]
    return a

def insertion_sort(a):
    for i in range(1, len(a)):
        x, j = a[i], i - 1
        while j >= 0 and a[j] > x:        # strict >: equal elements keep their order (stable)
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = x
    return a

def bubble_sort(a):
    for end in range(len(a) - 1, 0, -1):
        swapped = False
        for j in range(end):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break
    return a
```

Insertion sort is what you use on small or nearly sorted arrays; Python's own sort (Timsort) uses it on short runs. Its cost is exactly the number of inversions plus n, which is the bridge to the next section.

## 2. Merge sort, and counting inversions

> **Before you read.** Merging two sorted halves: when you take an element from the right half, how many inversions does that element form with the left half?

**Invariant of the merge:** `out` holds the smallest elements of both halves in sorted order; `i` and `j` point at the smallest elements not yet taken from each half.

When the right element `R[j]` is taken before the remaining left elements `L[i:]`, it is smaller than all of them, so it forms `len(L) - i` inversions with the left half. Inversions inside each half are counted by the recursive calls. Total O(n log n), against O(n^2) for checking all pairs.

```python
def sort_count(a):
    """Return (sorted copy of a, number of pairs i < j with a[i] > a[j])."""
    if len(a) <= 1:
        return a[:], 0
    mid = len(a) // 2
    L, x = sort_count(a[:mid])
    R, y = sort_count(a[mid:])
    out, i, j, inv = [], 0, 0, x + y
    while i < len(L) and j < len(R):
        if L[i] <= R[j]:                  # <= keeps equal elements in order: stable, and equal pairs are not inversions
            out.append(L[i]); i += 1
        else:
            out.append(R[j]); j += 1
            inv += len(L) - i
    out += L[i:] + R[j:]
    return out, inv
```

The recurrence is T(n) = 2T(n/2) + O(n), so O(n log n) time; O(n) extra space for the merges. The same "count while merging" idea returns on Day 41, where a Fenwick tree does the same job.

## 3. Quicksort and quickselect

> **Before you read.** Partition around a pivot p so that everything smaller is left of p and everything larger is right of it. Write the invariant of the scanning loop with one boundary index.

**Lomuto partition invariant:** with the pivot moved to `a[hi]`, at every step `a[lo:b]` < p and `a[b:i]` >= p, where `b` is the boundary and `i` scans. At the end, swap the pivot into `a[b]`: it is in its final sorted position.

```python
import random

def partition(a, lo, hi):                 # inclusive bounds; returns the pivot's final index
    r = random.randint(lo, hi)
    a[r], a[hi] = a[hi], a[r]
    p, b = a[hi], lo
    for i in range(lo, hi):
        if a[i] < p:
            a[b], a[i] = a[i], a[b]
            b += 1
    a[b], a[hi] = a[hi], a[b]
    return b

def quicksort(a, lo=0, hi=None):
    if hi is None:
        hi = len(a) - 1
    while lo < hi:
        m = partition(a, lo, hi)
        if m - lo < hi - m:               # recurse on the smaller side: O(log n) stack
            quicksort(a, lo, m - 1); lo = m + 1
        else:
            quicksort(a, m + 1, hi); hi = m - 1
    return a

def quickselect(a, k):                    # k-th smallest, 0-based, average O(n)
    lo, hi = 0, len(a) - 1
    while True:
        m = partition(a, lo, hi)
        if m == k:
            return a[m]
        if m < k:
            lo = m + 1
        else:
            hi = m - 1
```

**Costs.** Average O(n log n) (quicksort) and O(n) (quickselect); worst case O(n^2) when the pivot is always the smallest or largest. A random pivot makes that unlikely for any input. Many equal elements still hurt Lomuto: every element equal to p lands on one side. A three-way partition (less, equal, greater, as in Sort Colors on Day 4) fixes it. Quicksort is not stable.

## 4. When the values are small integers

Counting sort: count each value, then write them out in order. O(n + range) time, O(range) space, and it can be made stable. Radix sort applies it digit by digit. Use them when the range is small compared with n log n; mention them when an interviewer asks whether O(n log n) is optimal (it is, for comparison sorts).

## Traps

- `while j >= 0 and a[j] >= x` in insertion sort: correct order, but no longer stable.
- In the merge, `<` instead of `<=`: equal elements swap order (not stable) and, when counting inversions, equal pairs are counted as inversions.
- Recursing on both sides of quicksort without care: O(n) recursion depth on bad pivots, which crashes Python.
- Quickselect on a list you still need in its original order: it rearranges the list. Copy first if needed.

## Practice

Today's Striver A2Z bank (selection, bubble, insertion, merge and quick sort, count inversions). From a blank editor: LeetCode 912 (Sort an Array, which you met on Day 13) with merge sort and then with quicksort, writing the invariant before the code. Quickselect comes back on Day 18 with the k-th largest element.
