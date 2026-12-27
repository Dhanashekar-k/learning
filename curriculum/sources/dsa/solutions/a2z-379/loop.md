# Check if the Array is Sorted II: model 7-step loop

[Check if Array Is Sorted and Rotated (LeetCode 1752, Striver A2Z item)](https://leetcode.com/problems/check-if-array-is-sorted-and-rotated/) · Day 15, optional · Tools allowed: Days 1 to 15 (recursion, Day 15; sorting, Day 13)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 100; values 1 to 100 [Likely].
- One pass counting descents is O(n) [Certain].

**Common wrong turn here:** checking only that the array is sorted (rotation is allowed).

## 2. Contract
- **Input:** `nums`.
- **Output:** `True` if nums is some rotation (possibly zero) of a non-decreasing array [Certain].
- **Edge cases the output must handle:**
  - already sorted;
  - all equal;
  - two descents (False).

**Common wrong turn here:** treating the wrap-around pair as irrelevant.

## 3. Brute force
Try every rotation and test whether it is non-decreasing. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** testing only rotations by one.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Testing every rotation re-checks the same neighbour pairs, though a rotation of a sorted array has at most one descent when the array is read circularly.

**Common wrong turn here:** not naming the circular descent count.

## 6. Tool and invariant
> Count i with nums[i] > nums[(i + 1) % n]; the answer is True exactly when the count is at most 1.

**Common wrong turn here:** not including the pair (last, first).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. count = 0.
2. For each i, compare with the next element circularly.
3. Return count ≤ 1.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 4, 5, 1, 2]` | `True` | the ordinary case |
| `nums = [2, 1, 3, 4]` | `False` | two descents |
| `nums = [1, 2, 3]` | `True` | no rotation |
| `nums = [1, 1, 1]` | `True` | all equal |
| `nums = [2, 1]` | `True` | two elements |

**Common wrong turn here:** no two-descent test.

## If you got stuck
- **At step 3:** a comprehension gap. Count the descents of [2, 1, 3, 4] circularly.
- **At step 5:** the real algorithmic difficulty. Why can a sorted rotation have only one descent?
- **At step 7:** an implementation problem. Include the wrap-around pair.
