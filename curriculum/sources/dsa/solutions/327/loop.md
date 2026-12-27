# 327. Count of Range Sum: model 7-step loop

[LeetCode 327](https://leetcode.com/problems/count-of-range-sum/) · Day 41, optional · Tools allowed: Days 1 to 41 (Fenwick and segment trees, Day 41)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5, values in 32-bit range [Likely].
- O(n log n) with merge sort or a Fenwick tree over prefix sums [Certain].

**Common wrong turn here:** a sliding window (negative values break it).

## 2. Contract
- **Input:** `nums`, lower, upper.
- **Output:** the number of (i, j), i ≤ j, with lower ≤ nums[i] + … + nums[j] ≤ upper [Certain].
- **Edge cases the output must handle:**
  - negative values;
  - lower = upper;
  - a single element.

**Common wrong turn here:** counting only non-empty ranges incorrectly (all ranges here are non-empty).

## 3. Brute force
Check every range with running sums. Time O(n²), space O(1) [Certain].

**Common wrong turn here:** recomputing each range sum from scratch (O(n³)).

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** nothing much faster.

## 5. Redundancy
> Each range sum is P[j] − P[i]; for every j, the valid i are those with P[i] in [P[j] − upper, P[j] − lower], which a sorted structure counts in O(log n) instead of scanning.

**Common wrong turn here:** not naming the prefix-sum window.

## 6. Tool and invariant
> Merge sort on P: when merging halves, for each left value two monotone pointers in the sorted right half bracket the right values within [left + lower, left + upper].

**Common wrong turn here:** counting pairs inside the same half twice.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Prefix sums P with P[0] = 0.
2. Merge sort P, counting cross pairs with two pointers before merging.
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [-2, 5, -1], lower = -2, upper = 2` | `3` | the ordinary case |
| `nums = [0], lower = 0, upper = 0` | `1` | single element |
| `nums = [1, 1], lower = 3, upper = 5` | `0` | none |
| `nums = [-1, 1], lower = 0, upper = 0` | `1` | negative values |

**Common wrong turn here:** no negative-values test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the prefix sums of the first test.
- **At step 5:** the real algorithmic difficulty. For a fixed j, which i work?
- **At step 7:** an implementation problem. Count cross pairs during the merge.
