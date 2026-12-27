# 213. House Robber II: model 7-step loop

[LeetCode 213](https://leetcode.com/problems/house-robber-ii/) · Day 29 · Tools allowed: Days 1 to 29 (1-D DP, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 100; 0 ≤ nums[i] ≤ 1000; the houses form a circle [Likely].
- O(n) by reducing to House Robber twice [Certain].

**Common wrong turn here:** running House Robber once and then "fixing" the case where both ends are robbed.

## 2. Contract
- **Input:** `nums` around a circle (first and last houses are neighbours).
- **Output:** the largest sum with no two adjacent houses, counting the first and last as adjacent [Certain].
- **Edge cases the output must handle:**
  - one house (it can be robbed);
  - two houses (the larger one);
  - the best line answer uses both ends.

**Common wrong turn here:** excluding both ends at once, which loses answers that use one end.

## 3. Brute force
Try every subset of houses, reject those with circular neighbours, keep the best sum. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** checking adjacency without the wrap-around pair (n − 1, 0).

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** a DP with an extra "first house robbed" dimension, correct but more state than needed.

## 5. Redundancy
> Enumerating subsets ignores that the circle only adds one constraint, and every valid set misses house 0 or misses house n − 1, so two straight-line House Robber runs cover all cases.

**Common wrong turn here:** "subsets are many" without spotting the case split on the ends.

## 6. Tool and invariant
> The answer is `max(rob(nums[1:]), rob(nums[:-1]))` for n ≥ 2, where `rob` is the line version, because each valid circular set lies entirely within one of the two lines and each line's sets are valid on the circle.

**Common wrong turn here:** forgetting n = 1, where both slices are empty.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If n = 1, return nums[0].
2. Run line House Robber on `nums[1:]` and on `nums[:-1]`.
3. Return the larger.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [2, 3, 2]` | `3` | ends are neighbours |
| `nums = [1, 2, 3, 1]` | `4` | the ordinary case |
| `nums = [5]` | `5` | one house |
| `nums = [1, 3]` | `3` | two houses |
| `nums = [200, 3, 140, 20, 10]` | `340` | uses house 0 but not house 4 |

**Common wrong turn here:** no single-house test.

## If you got stuck
- **At step 3:** a comprehension gap. Why is [2, 3, 2] not 4?
- **At step 5:** the real algorithmic difficulty. Split on "house 0 unused" versus "house n − 1 unused".
- **At step 7:** an implementation problem. Handle n = 1 before slicing.
