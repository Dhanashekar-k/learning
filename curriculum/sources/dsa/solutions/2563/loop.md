# 2563. Count the Number of Fair Pairs: model 7-step loop

[LeetCode 2563](https://leetcode.com/problems/count-the-number-of-fair-pairs/) · Day 41 (review) · Tools allowed: Days 1 to 41 (sorting with two pointers or binary search, Days 4, 10 and 13).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; values and bounds within ±10^9 [Likely].
- O(n^2) pairs is 5·10^9: too slow. Sorting plus two pointers is O(n log n) [Certain].

**Common wrong turn here:** thinking sorting breaks the i < j condition (pairs are unordered, so it does not).

## 2. Contract
- **Input:** `nums`, `lower`, `upper`.
- **Output:** the number of pairs i < j with lower ≤ nums[i] + nums[j] ≤ upper [Certain].
- **Edge cases the output must handle:**
  - lower == upper;
  - negative values;
  - n = 1 (0 pairs).

**Common wrong turn here:** counting a pair (i, i).

## 3. Brute force
Check every pair. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** j starting at 0.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** a Fenwick tree over compressed sums, which works but is heavier.

## 5. Redundancy
> Checking every pair repeats work, though once the array is sorted the partners of each element with sum ≤ bound form a prefix, so counting pairs with sum ≤ upper and subtracting pairs with sum ≤ lower − 1 takes one two-pointer sweep each.

**Common wrong turn here:** "pairs are many" without the "at most" decomposition.

## 6. Tool and invariant
> `count(bound)`: on the sorted array with l = 0, r = n − 1, if a[l] + a[r] ≤ bound then every index in (l, r] pairs with l, so add r − l and advance l; otherwise move r left; the answer is count(upper) − count(lower − 1).

**Common wrong turn here:** adding r − l + 1, which pairs l with itself.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort.
2. Two-pointer `count(bound)`.
3. Return `count(upper) − count(lower − 1)`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [0, 1, 7, 4, 4, 5], lower = 3, upper = 6` | `6` | the ordinary case |
| `nums = [1, 7, 9, 2, 5], lower = 11, upper = 11` | `1` | lower equals upper |
| `nums = [1], lower = 0, upper = 5` | `0` | one element |
| `nums = [0, 0], lower = 0, upper = 0` | `1` | zeros |
| `nums = [-1, 0, 1], lower = -1, upper = 1` | `3` | negatives |

**Common wrong turn here:** no negative test.

## If you got stuck
- **At step 3:** a comprehension gap. List the six pairs of the first test.
- **At step 5:** the real algorithmic difficulty here is small: a range count is the difference of two "at most" counts.
- **At step 7:** an implementation problem. Add r − l, not r − l + 1.
