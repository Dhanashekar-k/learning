# 4. Median of Two Sorted Arrays: model 7-step loop

[LeetCode 4](https://leetcode.com/problems/median-of-two-sorted-arrays/) · Day 14, coverage set · Tools allowed: Days 1 to 14 (binary search on boundaries, Days 10 and 11).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Lengths m and n up to 1000 each, m + n ≥ 1; values within ±10^6; the statement asks for O(log(m + n)) [Likely].
- Merging (O(m + n)) would pass on time; the requirement sets the target [Certain].

**Common wrong turn here:** binary-searching on values instead of on positions, then struggling with duplicates.

## 2. Contract
- **Input:** two sorted lists `nums1` and `nums2`.
- **Output:** the median of all m + n values as a float (the middle value, or the mean of the two middle values for an even total) [Certain].
- **Edge cases the output must handle:**
  - one list empty;
  - all of one list smaller than the other;
  - duplicates across lists;
  - odd and even totals.

**Common wrong turn here:** integer division of the two middle values.

## 3. Brute force
Merge the two lists and read the middle. Time O(m + n), space O(m + n) [Certain].

**Common wrong turn here:** concatenating and sorting (O((m + n) log)), which ignores that both are sorted.

## 4. Target complexity
O(log min(m, n)) [Certain].

**Common wrong turn here:** halving both arrays at once without a clear invariant.

## 5. Redundancy
> The merge visits about half of all elements to reach the middle, though the median is fixed by a single cut of the shorter array (the cut of the longer one is then forced), and whether a cut is too far left or right can be tested in O(1).

**Common wrong turn here:** "merging is slow" without the cut formulation.

## 6. Tool and invariant
> Choose i elements from the shorter array A and j = half − i from B for the left half; the cut is correct exactly when `A[i − 1] ≤ B[j]` and `B[j − 1] ≤ A[i]`, and if `A[i − 1] > B[j]` the correct i is smaller, otherwise larger, so binary search on i over `[0, len(A)]`.

**Common wrong turn here:** forgetting to treat out-of-range neighbours as −infinity and +infinity at the edges.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Make A the shorter list; `half = (m + n + 1) // 2`; `lo, hi = 0, len(A)`.
2. Loop: `i = (lo + hi) // 2`, `j = half − i`; read `Aleft, Aright, Bleft, Bright` with ±infinity outside.
3. If `Aleft > Bright`, `hi = i − 1`; elif `Bleft > Aright`, `lo = i + 1`; else the median is `max(Aleft, Bleft)` for odd totals or the mean of that and `min(Aright, Bright)` for even.

| Input | Expected | What it catches |
|---|---|---|
| `nums1 = [1, 3], nums2 = [2]` | `2.0` | odd total |
| `nums1 = [1, 2], nums2 = [3, 4]` | `2.5` | even total, disjoint ranges |
| `nums1 = [], nums2 = [1]` | `1.0` | one list empty |
| `nums1 = [2], nums2 = []` | `2.0` | the other list empty |
| `nums1 = [1, 1], nums2 = [1, 1]` | `1.0` | duplicates |
| `nums1 = [1, 2, 3, 4, 5], nums2 = [6, 7, 8, 9, 10, 11]` | `6.0` | everything in one list smaller |

**Common wrong turn here:** searching over the longer array, where j can go negative.

## If you got stuck
- **At step 3:** a comprehension gap. Merge the two examples by hand and point at the median.
- **At step 5:** the real algorithmic difficulty. Reformulate the median as "a split into a left half and a right half where everything left is ≤ everything right"; the split of A determines the split of B.
- **At step 7:** an implementation problem. Shorter array first, `half = (m + n + 1) // 2`, and ±infinity sentinels.
