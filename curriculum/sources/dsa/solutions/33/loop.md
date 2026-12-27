# 33. Search in Rotated Sorted Array: model 7-step loop

[LeetCode 33](https://leetcode.com/problems/search-in-rotated-sorted-array/) · Day 10, core · Tools allowed: Days 1 to 10 (binary search).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n between 1 and 5000; distinct values within ±10^4; possibly rotated; O(log n) is required [Likely].
- Distinct values are what make "which half is sorted" decidable from three comparisons [Certain].

**Common wrong turn here:** unrotating the array with a copy (O(n)) before searching.

## 2. Contract
- **Input:** a rotated sorted list `nums` of distinct values and `target`.
- **Output:** the index of `target`, or −1 [Certain].
- **Edge cases the output must handle:**
  - no rotation;
  - target in the left run vs the right run;
  - n = 1 or 2;
  - target absent but inside the value range.

**Common wrong turn here:** assuming the rotation point is in the middle.

## 3. Brute force
Linear scan. Time O(n), space O(1) [Certain].

**Common wrong turn here:** none; it is the oracle.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** finding the rotation point and then searching both halves anyway.

## 5. Redundancy
> The scan checks every element, though at any middle point at least one half is sorted, and a range check on that half decides which half can contain the target.

**Common wrong turn here:** "it ignores sortedness" without the "one half is always sorted" observation.

## 6. Tool and invariant
> Keep the target, if present, inside `[lo, hi]`; at each step either `nums[lo..mid]` or `nums[mid..hi]` is sorted, and testing whether the target lies within the sorted half's end values tells which half to keep.

**Common wrong turn here:** using strict comparisons at the ends of the sorted half, which drops a target equal to `nums[lo]`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `lo, hi = 0, n − 1`.
2. While `lo <= hi`: `mid`; if `nums[mid] == target`, return mid.
3. If `nums[lo] <= nums[mid]` (left half sorted): keep the left half if `nums[lo] <= target < nums[mid]`, else the right half. Otherwise (right half sorted): keep the right half if `nums[mid] < target <= nums[hi]`, else the left half.
4. Return −1.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [4, 5, 6, 7, 0, 1, 2], target = 0` | `4` | target in the right run |
| `nums = [4, 5, 6, 7, 0, 1, 2], target = 3` | `-1` | absent |
| `nums = [1], target = 0` | `-1` | n = 1, absent |
| `nums = [3, 1], target = 1` | `1` | n = 2, rotated |
| `nums = [5, 1, 3], target = 5` | `0` | target equal to `nums[lo]` |
| `nums = [1, 3], target = 3` | `1` | not rotated |

**Common wrong turn here:** testing `nums[lo] < nums[mid]` (strict) for "left half sorted", which fails when `lo == mid`.

## If you got stuck
- **At step 3:** a comprehension gap. Mark the two sorted runs of the first example.
- **At step 5:** the real algorithmic difficulty. Cut anywhere: one side is a sorted run, and a sorted run answers "is the target in here?" with two comparisons.
- **At step 7:** an implementation problem. Inclusive bounds on the sorted side, and `<=` in the sortedness test.
