# 303. Range Sum Query - Immutable: model 7-step loop

[LeetCode 303](https://leetcode.com/problems/range-sum-query-immutable/) · Day 6, core · Tools allowed: Days 1 to 6 (prefix sums).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^4; values in [-10^5, 10^5]; up to 10^4 calls to `sumRange`; the array never changes [Likely].
- Summing each range from scratch is O(n) per call, up to 10^8 in total: too slow. One O(n) preprocessing step and O(1) per query fits [Certain].
- "Immutable" is the constraint that makes precomputation pay off [Certain].

**Common wrong turn here:** optimising the constructor; it runs once, while queries run up to 10^4 times.

## 2. Contract
- **Input:** a class `NumArray` built from `nums`, then calls `sumRange(left, right)` with `0 ≤ left ≤ right < n`.
- **Output:** each call returns `nums[left] + ... + nums[right]` (inclusive) [Certain].
- **Edge cases the output must handle:**
  - `left == right` (a single element);
  - `left == 0` (a range starting at the first element);
  - the full range;
  - negative values.

**Common wrong turn here:** treating `right` as exclusive.

## 3. Brute force
Store `nums`; each query sums the slice. Time O(right − left + 1) per query, O(n·q) total; space O(n) [Certain].

**Common wrong turn here:** calling `sum(nums[left:right + 1])` O(1); slicing and summing are both linear.

## 4. Target complexity
O(n) once, then O(1) per query [Certain].

**Common wrong turn here:** caching answers per `(left, right)` pair, which helps only repeated queries and can use O(n^2) memory.

## 5. Redundancy
> Each query re-adds elements that earlier queries already summed, though every range sum is the difference of two prefix sums computed once.

**Common wrong turn here:** saying "queries overlap"; they need not overlap at all for prefix sums to help.

## 6. Tool and invariant
> A prefix array with `pre[0] = 0` and `pre[i]` = the sum of the first i elements, so the sum of `nums[left..right]` is `pre[right + 1] − pre[left]`.

**Common wrong turn here:** defining `pre[i]` as the sum through index i, then mishandling `left = 0` (needs `pre[−1]`).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. In the constructor, build `pre` of length n + 1: `pre[0] = 0`, `pre[i + 1] = pre[i] + nums[i]`.
2. `sumRange(left, right)` returns `pre[right + 1] − pre[left]`.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["NumArray", "sumRange", "sumRange", "sumRange"], args = [[[-2, 0, 3, -5, 2, -1]], [0, 2], [2, 5], [0, 5]]` | `[None, 1, -1, -3]` | the ordinary case, including `left = 0` |
| `ops = ["NumArray", "sumRange"], args = [[[7]], [0, 0]]` | `[None, 7]` | a single element |
| `ops = ["NumArray", "sumRange", "sumRange"], args = [[[1, 2, 3]], [1, 1], [2, 2]]` | `[None, 2, 3]` | `left == right`, including the last index |
| `ops = ["NumArray", "sumRange"], args = [[[-100000, -100000]], [0, 1]]` | `[None, -200000]` | negative extremes |
| `ops = ["NumArray", "sumRange", "sumRange"], args = [[[5, -5, 5]], [0, 1], [0, 2]]` | `[None, 0, 5]` | sums that cancel |

**Common wrong turn here:** an off-by-one between array index and prefix index (`pre[right] − pre[left]` drops the last element).

## If you got stuck
- **At step 3:** a comprehension gap. Note that the array is fixed and queries are many; that is the whole hint.
- **At step 5:** the real algorithmic difficulty. Write a range sum as "everything up to right, minus everything before left"; both are prefix sums.
- **At step 7:** an implementation problem. Use the n + 1 array with `pre[0] = 0` so that no query needs a special case.
