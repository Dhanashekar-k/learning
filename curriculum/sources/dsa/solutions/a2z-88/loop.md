# Search in rotated sorted array-II: model 7-step loop

[Search in Rotated Sorted Array II (LeetCode 81, Striver A2Z item)](https://leetcode.com/problems/search-in-rotated-sorted-array-ii/) · Day 10, optional · Tools allowed: Days 1 to 10 (binary search on boundaries, Day 10)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 5000; values within ±10^4; duplicates allowed [Likely].
- With duplicates the worst case is O(n); typical cases are O(log n) [Certain].

**Common wrong turn here:** claiming O(log n) worst case (duplicates like [1, 1, 1, 2, 1, 1] defeat it).

## 2. Contract
- **Input:** `nums` (a rotated non-decreasing array), `target`.
- **Output:** `True` if target occurs [Certain].
- **Edge cases the output must handle:**
  - all equal except one;
  - target at the rotation point;
  - no rotation.

**Common wrong turn here:** returning an index (this version returns a boolean).

## 3. Brute force
Linear scan. Time O(n), space O(1) [Certain].

**Common wrong turn here:** none: the scan is simply correct.

## 4. Target complexity
O(log n) typical, O(n) worst case [Certain].

**Common wrong turn here:** promising O(log n) always.

## 5. Redundancy
> A scan ignores that at least one half around mid is sorted, which lets binary search discard half the range, except when nums[lo] == nums[mid] == nums[hi] hides which half is sorted.

**Common wrong turn here:** not handling the equal-ends case.

## 6. Tool and invariant
> If nums[lo] == nums[mid] == nums[hi], shrink both ends by one; else if the left half is sorted, keep it when target lies in it, otherwise the right half; symmetric for a sorted right half.

**Common wrong turn here:** shrinking only one end in the ambiguous case (both are safe to drop once checked against target).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo, hi = 0, n − 1.
2. Return True at a hit; resolve ambiguity; otherwise keep the half that must contain target.
3. Return False.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [2, 5, 6, 0, 0, 1, 2], target = 0` | `True` | the ordinary case |
| `nums = [2, 5, 6, 0, 0, 1, 2], target = 3` | `False` | absent |
| `nums = [1, 0, 1, 1, 1], target = 0` | `True` | ambiguous ends |
| `nums = [1], target = 1` | `True` | one element |
| `nums = [1, 1, 1, 1], target = 2` | `False` | all equal |

**Common wrong turn here:** no ambiguous-ends test.

## If you got stuck
- **At step 3:** a comprehension gap. Why can't you tell the sorted half in [1, 0, 1, 1, 1]?
- **At step 5:** the real algorithmic difficulty. What does a sorted half let you decide?
- **At step 7:** an implementation problem. Shrink both ends when all three are equal.
