# 40. Combination Sum II: model 7-step loop

[LeetCode 40](https://leetcode.com/problems/combination-sum-ii/) · Day 21, coverage set · Tools allowed: Days 1 to 21 (backtracking with duplicate skipping, Day 19).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 100 candidates, values from 1 to 50 (duplicates allowed); target from 1 to 30 [Likely].
- 2^100 subsets is impossible, but the small target bounds how deep a branch can go, and sorting allows an early break [Certain].

**Common wrong turn here:** enumerating subsets and deduplicating, which cannot finish at n = 100.

## 2. Contract
- **Input:** `candidates` and `target`.
- **Output:** every distinct multiset of candidates (each position used at most once) summing to target, any order [Certain].
- **Edge cases the output must handle:**
  - duplicates that would create the same combination twice;
  - no combination;
  - many equal candidates.

**Common wrong turn here:** reusing an element (that is Combination Sum I).

## 3. Brute force
Try every subset of positions, keep those summing to target, deduplicate their sorted tuples. Time O(n·2^n), space likewise [Certain].

**Common wrong turn here:** deduplicating unsorted tuples.

## 4. Target complexity
Output-sensitive: proportional to the pruned search tree [Certain].

**Common wrong turn here:** expecting a polynomial bound.

## 5. Redundancy
> The brute force builds the same multiset from different copies of equal values and explores sums that already exceed the target, though after sorting only the first copy of a value may open a branch at each depth, and the loop can stop as soon as a candidate exceeds what remains.

**Common wrong turn here:** handling duplicates without also pruning by the target.

## 6. Tool and invariant
> Sort; `go(start, remaining)` tries each `i ≥ start`, skipping `i > start` with `c[i] == c[i − 1]`, breaking when `c[i] > remaining`, and recursing with `i + 1` because each element is used at most once.

**Common wrong turn here:** skipping duplicates with `i > 0`, which forbids using two equal values in one combination.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort; `go(0, target)`.
2. If `remaining == 0`, record a copy of `path`.
3. Loop as described, append, recurse with `i + 1`, pop.

| Input | Expected | What it catches |
|---|---|---|
| `candidates = [10, 1, 2, 7, 6, 1, 5], target = 8` | `[[1, 1, 6], [1, 2, 5], [1, 7], [2, 6]]` | the ordinary case |
| `candidates = [2, 5, 2, 1, 2], target = 5` | `[[1, 2, 2], [5]]` | duplicates |
| `candidates = [1], target = 2` | `[]` | impossible |
| `candidates = [1, 1, 1, 1], target = 2` | `[[1, 1]]` | many equal values |
| `candidates = [3, 3], target = 3` | `[[3]]` | one copy suffices |

**Common wrong turn here:** comparing order; the checker compares sets of multisets.

## If you got stuck
- **At step 3:** a comprehension gap. Find the combinations for the second test by hand.
- **At step 5:** the real algorithmic difficulty. It is Subsets II with a target: skip equal siblings and prune by the remainder.
- **At step 7:** an implementation problem. Skip with `i > start`, recurse with `i + 1`.
