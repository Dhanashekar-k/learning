# 153. Find Minimum in Rotated Sorted Array: model 7-step loop

[LeetCode 153](https://leetcode.com/problems/find-minimum-in-rotated-sorted-array/) · Day 10, core · Tools allowed: Days 1 to 10 (binary search on a boundary).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n between 1 and 5000; values distinct, within ±5000; a sorted array rotated between 1 and n times; O(log n) is required [Likely].
- Distinct values matter: with duplicates (LeetCode 154) the halving argument fails in the worst case [Certain].

**Common wrong turn here:** forgetting that a rotation by n leaves the array fully sorted, so the minimum can be at index 0.

## 2. Contract
- **Input:** a rotated sorted list `nums` of distinct values.
- **Output:** the minimum value [Certain].
- **Edge cases the output must handle:**
  - not rotated at all (minimum first);
  - minimum last (`[2, 1]`);
  - n = 1;
  - minimum right after the largest value in the middle.

**Common wrong turn here:** returning the index instead of the value.

## 3. Brute force
`min(nums)`, a linear scan. Time O(n), space O(1) [Certain].

**Common wrong turn here:** scanning for the first drop and forgetting the no-drop case.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** comparing `nums[mid]` with `nums[lo]`, which does not decide the side when the range is already sorted.

## 5. Redundancy
> The scan looks at every element, though comparing the middle with the last element tells which side of the rotation point the middle is on.

**Common wrong turn here:** "it does not use sortedness" without the comparison that makes halving possible.

## 6. Tool and invariant
> Every element of the left (larger) run is greater than `nums[-1]` and every element of the right run is at most `nums[-1]`, so "is `nums[i] <= nums[hi]`" is a boundary question; keeping the minimum's index inside `[lo, hi]` and moving to the side that contains the drop finds it.

**Common wrong turn here:** setting `hi = mid − 1` when `nums[mid] <= nums[hi]`, which can discard the minimum itself.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `lo, hi = 0, n − 1`.
2. While `lo < hi`: `mid = (lo + hi) // 2`; if `nums[mid] > nums[hi]`, the minimum is right of mid: `lo = mid + 1`; else it is at mid or left: `hi = mid`.
3. Return `nums[lo]`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 4, 5, 1, 2]` | `1` | the ordinary case |
| `nums = [4, 5, 6, 7, 0, 1, 2]` | `0` | the minimum after the middle |
| `nums = [11, 13, 15, 17]` | `11` | rotated n times (sorted) |
| `nums = [2, 1]` | `1` | the minimum last |
| `nums = [1]` | `1` | n = 1 |
| `nums = [5, 1, 2, 3, 4]` | `1` | the minimum at index 1 |

**Common wrong turn here:** testing only rotations where the minimum is in the right half.

## If you got stuck
- **At step 3:** a comprehension gap. Plot the values of the first example; there is one drop.
- **At step 5:** the real algorithmic difficulty. Find a yes/no question that is false then true along the array: "is this value at most the last value?" is exactly that.
- **At step 7:** an implementation problem. Compare with `nums[hi]`, keep `hi = mid`, loop while `lo < hi`.
