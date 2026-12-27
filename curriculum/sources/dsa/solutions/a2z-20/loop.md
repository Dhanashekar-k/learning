# Count Inversions: model 7-step loop

[Count Inversions (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/inversion-of-array-1587115620/1) · Day 15, optional · Tools allowed: Days 1 to 15 (recursion, Day 15; sorting, Day 13); merge sort, Day 13; a Fenwick tree is taught on Day 41

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `inversionCount(self, arr)` counting pairs i < j with arr[i] > arr[j] [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5; values up to 10^18 [Unclear].
- All pairs is 5·10^9: too slow; merge-sort counting is O(n log n) [Certain].

**Common wrong turn here:** counting pairs with arr[i] ≥ arr[j] (equal values are not inversions).

## 2. Contract
- **Input:** `arr`.
- **Output:** the number of inversions [Certain].
- **Edge cases the output must handle:**
  - sorted (0);
  - reverse sorted (n(n − 1)/2);
  - duplicates.

**Common wrong turn here:** counting equal pairs.

## 3. Brute force
Every pair. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** i ≤ j instead of i < j.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** nothing much faster in general.

## 5. Redundancy
> Checking every pair ignores that while merging two sorted halves, each element taken from the right half is smaller than all remaining elements of the left half, so it accounts for that many inversions at once.

**Common wrong turn here:** not naming the count added during the merge.

## 6. Tool and invariant
> During the merge, when right[j] < left[i], add len(left) − i (all remaining left elements are greater); take from the left on ties so equal values add nothing.

**Common wrong turn here:** adding 1 instead of the number of remaining left elements.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Merge sort that returns (sorted, count).
2. Add cross counts during the merge.
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [2, 4, 1, 3, 5]` | `3` | the ordinary case |
| `arr = [2, 3, 4, 5, 6]` | `0` | sorted |
| `arr = [5, 4, 3, 2, 1]` | `10` | reverse sorted |
| `arr = [10, 10, 10]` | `0` | equal values |

**Common wrong turn here:** no equal-values test.

## If you got stuck
- **At step 3:** a comprehension gap. List the inversions of [2, 4, 1, 3, 5].
- **At step 5:** the real algorithmic difficulty. When the merge takes from the right, how many inversions does that element close?
- **At step 7:** an implementation problem. Take from the left on ties.
