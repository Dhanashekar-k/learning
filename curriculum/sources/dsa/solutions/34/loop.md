# 34. Find First and Last Position of Element in Sorted Array: model 7-step loop

[LeetCode 34](https://leetcode.com/problems/find-first-and-last-position-of-element-in-sorted-array/) · Day 10, core · Tools allowed: Days 1 to 10 (binary search on boundaries).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n between 0 and 10^5; sorted non-decreasing, duplicates allowed; values and target within ±10^9; O(log n) is required [Likely].
- Finding one copy and expanding outwards is O(n) when the whole array is the target [Certain].

**Common wrong turn here:** binary-searching for any copy and then walking left and right, which is linear on `[8, 8, ..., 8]`.

## 2. Contract
- **Input:** a sorted list `nums` and `target`.
- **Output:** `[first index, last index]` of `target`, or `[-1, -1]` [Certain].
- **Edge cases the output must handle:**
  - empty list;
  - one copy (first equals last);
  - every element equal to the target;
  - target absent but inside the value range.

**Common wrong turn here:** forgetting the empty list (index errors).

## 3. Brute force
Scan for the first and last occurrence. Time O(n), space O(1) [Certain].

**Common wrong turn here:** returning the first and last occurrence of a different value after an off-by-one.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** two separate bespoke searches with different conventions; one boundary function suffices.

## 5. Redundancy
> The scan visits every element, though the answer is just two boundaries (first ≥ target and first > target) that halving finds directly.

**Common wrong turn here:** saying "expand from a found copy" is the improvement; that is still linear.

## 6. Tool and invariant
> A lower-bound search returns the first index whose value is at least a given x; the first position is `lower(target)` and the last is `lower(target + 1) − 1`, and the target is present exactly when the first position holds it.

**Common wrong turn here:** computing the last position as `lower(target) + count` with a scan.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Write `lower(x)` on the half-open range `[0, n)`.
2. `i = lower(target)`; if `i == n` or `nums[i] != target`, return `[-1, -1]`.
3. Return `[i, lower(target + 1) − 1]`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [5, 7, 7, 8, 8, 10], target = 8` | `[3, 4]` | the ordinary case |
| `nums = [5, 7, 7, 8, 8, 10], target = 6` | `[-1, -1]` | absent inside the range |
| `nums = [], target = 0` | `[-1, -1]` | empty list |
| `nums = [1], target = 1` | `[0, 0]` | one copy |
| `nums = [2, 2, 2, 2], target = 2` | `[0, 3]` | all copies |
| `nums = [1, 3], target = 3` | `[1, 1]` | the last element |

**Common wrong turn here:** testing without an all-equal array, which hides a linear expansion.

## If you got stuck
- **At step 3:** a comprehension gap. Mark the first and last 8 in the first example and note what lies on each side of them.
- **At step 5:** the real algorithmic difficulty. Rephrase both ends as boundaries of yes/no questions on sorted data.
- **At step 7:** an implementation problem. One `lower` function used twice; check presence before reading the second boundary.
