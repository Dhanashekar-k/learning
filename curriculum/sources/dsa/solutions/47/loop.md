# 47. Permutations II: model 7-step loop

[LeetCode 47](https://leetcode.com/problems/permutations-ii/) · Day 19, optional · Tools allowed: Days 1 to 19 (backtracking, Day 19)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 8; values within ±10 [Likely].
- At most 8! = 40320 permutations [Certain].

**Common wrong turn here:** generating all permutations and deduplicating with a set (works, but wastes the duplicate branches).

## 2. Contract
- **Input:** `nums` (may contain duplicates).
- **Output:** all distinct permutations, in any order [Certain].
- **Edge cases the output must handle:**
  - all equal (one permutation);
  - no duplicates (n!);
  - two pairs of duplicates.

**Common wrong turn here:** returning duplicates.

## 3. Brute force
itertools.permutations into a set. Time O(n! · n), space O(n! · n) [Certain].

**Common wrong turn here:** a set of lists (lists are unhashable).

## 4. Target complexity
O(distinct permutations · n) [Certain].

**Common wrong turn here:** trying to beat the output size.

## 5. Redundancy
> Generating every ordering builds the same permutation once per arrangement of equal values, though sorting and skipping an equal value whose previous copy is unused at this level builds each distinct permutation once.

**Common wrong turn here:** not naming the skip rule.

## 6. Tool and invariant
> With nums sorted, at each position try index i only if unused and not (i > 0, nums[i] == nums[i − 1] and nums[i − 1] unused), so equal values are placed in index order.

**Common wrong turn here:** checking 'used[i − 1]' instead of 'not used[i − 1]' (both work, but mixing them breaks dedup).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort; used = [False] · n.
2. Backtrack over positions with the skip rule.
3. Record copies at full length.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 1, 2]` | `[[1, 1, 2], [1, 2, 1], [2, 1, 1]]` | the ordinary case |
| `nums = [1, 2, 3]` | `[[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]` | distinct |
| `nums = [2, 2, 2]` | `[[2, 2, 2]]` | all equal |
| `nums = [0]` | `[[0]]` | one element |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. Why does [1, 1, 2] have only three permutations?
- **At step 5:** the real algorithmic difficulty. When is choosing an equal value a repeat?
- **At step 7:** an implementation problem. Sort first.
