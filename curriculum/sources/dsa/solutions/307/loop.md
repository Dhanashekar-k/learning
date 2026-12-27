# 307. Range Sum Query - Mutable: model 7-step loop

[LeetCode 307](https://leetcode.com/problems/range-sum-query-mutable/) · Day 41 · Tools allowed: Days 1 to 41 (Fenwick trees and segment trees, Day 41).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 3·10^4; up to 3·10^4 calls to `update` and `sumRange` combined; values within ±100 [Likely].
- Summing a slice per query is O(n), up to 9·10^8 total: too slow. Fenwick or segment tree is O(log n) per call [Certain].

**Common wrong turn here:** a static prefix-sum array, which needs O(n) to repair after each update.

## 2. Contract
- **Input:** `NumArray(nums)`, then `update(index, val)` and `sumRange(left, right)` calls.
- **Output:** `sumRange` returns the sum of nums[left..right] inclusive under all updates so far; `update` sets nums[index] = val [Certain].
- **Edge cases the output must handle:**
  - left == right;
  - updates to the same index twice;
  - the full range.

**Common wrong turn here:** adding val in the tree instead of the difference val − old value.

## 3. Brute force
Keep the list; update in O(1), sum the slice in O(n). Space O(n) [Certain].

**Common wrong turn here:** an exclusive right bound.

## 4. Target complexity
O(log n) per call, O(n) build [Certain].

**Common wrong turn here:** square-root blocks, O(√n) per query, workable but slower.

## 5. Redundancy
> Summing a slice re-adds the same elements for every query, though a Fenwick tree stores partial sums over power-of-two blocks so that any prefix sum is the sum of O(log n) blocks, and one update touches only O(log n) blocks.

**Common wrong turn here:** "sums repeat" without naming a structure that supports both updates and queries.

## 6. Tool and invariant
> Fenwick tree (1-indexed): `tree[i]` holds the sum of nums over (i − lowbit(i), i]; prefix(i) walks i −= lowbit(i), update walks i += lowbit(i); sumRange(l, r) = prefix(r + 1) − prefix(l).

**Common wrong turn here:** mixing 0-indexed positions with the 1-indexed tree.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build the tree in O(n) by pushing each node into its parent `i + lowbit(i)`.
2. `update`: add the difference along i += lowbit(i).
3. `sumRange`: two prefix queries.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["NumArray", "sumRange", "update", "sumRange"], args = [[[1, 3, 5]], [0, 2], [1, 2], [0, 2]]` | `[None, 9, None, 8]` | the ordinary case |
| `ops = ["NumArray", "sumRange", "sumRange"], args = [[[7]], [0, 0], [0, 0]]` | `[None, 7, 7]` | one element |
| `ops = ["NumArray", "update", "update", "sumRange"], args = [[[1, 2, 3]], [1, 10], [1, 4], [1, 1]]` | `[None, None, None, 4]` | repeated updates use the difference |
| `ops = ["NumArray", "update", "sumRange", "sumRange"], args = [[[-1, 0, 1]], [0, 5], [0, 0], [1, 2]]` | `[None, None, 5, 1]` | negatives and single points |
| `ops = ["NumArray", "sumRange"], args = [[[0, 9, 5, 7, 3]], [4, 4]]` | `[None, 3]` | last index |

**Common wrong turn here:** no test with two updates to the same index.

## If you got stuck
- **At step 3:** a comprehension gap. Track nums through the first test.
- **At step 5:** the real algorithmic difficulty. Which structure supports both point updates and range sums in O(log n)?
- **At step 7:** an implementation problem. Store the current values to compute update differences.
