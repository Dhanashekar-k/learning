# Partition a set into two subsets with minimum absolute sum difference: model 7-step loop

[Partition Array Into Two Arrays to Minimize Sum Difference (LeetCode 2035, Striver A2Z item)](https://leetcode.com/problems/partition-array-into-two-arrays-to-minimize-sum-difference/) · Day 31, optional · Best tool: meet in the middle, built from bitmask enumeration and binary search (Days 10 and 13); it is not a named lesson in the plan

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

The linked problem requires two halves of equal size n and allows negative values, so the subset-sum DP of Day 31 does not apply. The A2Z item's title also fits the unrestricted version (any sizes, non-negative values), which the Day 31 DP solves in O(n · S).

## 1. Constraints
- 1 ≤ n ≤ 15, array length 2n, values in ±10^7 [Likely].
- C(30, 15) ≈ 1.6 · 10^8 splits is too many; each half has 2^15 = 32768 subsets, which is fine [Certain].

**Common wrong turn here:** a subset-sum DP over values (negative values up to 10^7 make the table impossible).

## 2. Contract
- **Input:** `nums` of length 2n.
- **Output:** the minimum |sum(A) − sum(B)| over splits into two arrays of n elements each [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - negative values;
  - a perfect split (0).

**Common wrong turn here:** ignoring the equal-size constraint.

## 3. Brute force
Try every choice of n indices for A. Time O(C(2n, n) · n), space O(n) [Certain].

**Common wrong turn here:** choosing any number of indices.

## 4. Target complexity
O(2^n · n) [Certain].

**Common wrong turn here:** O(C(2n, n)) enumeration.

## 5. Redundancy
> Each split is a choice of k elements from the left half and n − k from the right half, so sorting the right half's subset sums by size lets each left subset find its best partner by binary search instead of pairing with all.

**Common wrong turn here:** not naming the split by halves.

## 6. Tool and invariant
> For a left subset of size k and sum a, the best partner is the right subset of size n − k whose sum b makes 2(a + b) closest to the total; it sits next to the insertion point of (total − 2a)/2 in the sorted list.

**Common wrong turn here:** looking only at the insertion point and not its left neighbour.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Enumerate subset sums of each half, grouped by size; sort the right groups.
2. For each left (k, a): binary search the right group of size n − k for the sum nearest (total − 2a)/2.
3. Track the minimum |total − 2(a + b)|.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 9, 7, 3]` | `2` | the ordinary case |
| `nums = [-36, 36]` | `72` | n = 1 |
| `nums = [2, -1, 0, 4, -2, -9]` | `0` | perfect split |
| `nums = [1, 1]` | `0` | equal pair |

**Common wrong turn here:** no negative-values test.

## If you got stuck
- **At step 3:** a comprehension gap. Enumerate the splits of the first test.
- **At step 5:** the real algorithmic difficulty. How does a split decompose across the two halves?
- **At step 7:** an implementation problem. Check both neighbours of the insertion point.
