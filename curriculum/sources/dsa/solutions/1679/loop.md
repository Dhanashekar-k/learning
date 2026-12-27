# 1679. Max Number of K-Sum Pairs: model 7-step loop

[LeetCode 1679](https://leetcode.com/problems/max-number-of-k-sum-pairs/) · Test 1 cold set (unlabelled) · Best tool: a hash map of unpaired counts (Day 3), or sorting plus converging two pointers (Day 4).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; values and k between 1 and 10^9 [Likely].
- Repeatedly searching for partners is O(n^2) = 10^10: too slow; O(n) or O(n log n) fits [Certain].
- The value range rules out counting arrays; use a hash map or sorting [Certain].

**Common wrong turn here:** assuming each value can be used once overall rather than each element once.

## 2. Contract
- **Input:** a list `nums` and an integer `k`.
- **Output:** the maximum number of operations, each removing two elements that sum to k [Certain].
- **Edge cases the output must handle:**
  - pairs of equal values (`x + x = k`), which need two copies;
  - more copies on one side than the other (`[1, 1, 1]`, k = 2 gives 1);
  - no pair at all;
  - a single element.

**Common wrong turn here:** pairing an element with itself when `2x = k`.

## 3. Brute force
Repeatedly scan for any pair summing to k, remove both, and count, until no pair remains. Greedy removal is safe because x can only ever pair with k − x. Time O(n^2) or worse, space O(n) [Certain].

**Common wrong turn here:** believing the order of removals matters; within the class {x, k − x} any pairing yields min(count(x), count(k − x)) pairs.

## 4. Target complexity
O(n) on average with a hash map; O(n log n) with sorting [Certain].

**Common wrong turn here:** trying dynamic programming or matching algorithms; the structure is far simpler.

## 5. Redundancy
> The brute force rescans the remaining numbers for a partner each time, though the partner of x is always exactly k − x and only how many unpaired copies of it exist matters.

**Common wrong turn here:** "it removes elements from a list slowly"; the search is the cost.

## 6. Tool and invariant
> A map holding the counts of numbers not yet paired: when `x` arrives, if an unpaired `k − x` exists, pair them and decrement its count, otherwise record `x` as unpaired.

**Common wrong turn here:** recording `x` before checking for its partner, which lets `x` pair with itself when `2x = k`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `unpaired = {}`, `ops = 0`.
2. For each `x`: if `unpaired.get(k − x, 0) > 0`, decrement it and increment `ops`; else increment `unpaired[x]`.
3. Return `ops`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3, 4], k = 5` | `2` | the ordinary case |
| `nums = [3, 1, 3, 4, 3], k = 6` | `1` | equal values need two copies |
| `nums = [2, 2, 2, 2], k = 4` | `2` | all equal, `2x = k` |
| `nums = [5], k = 10` | `0` | a single element |
| `nums = [1, 1, 1], k = 2` | `1` | an odd count leaves one over |
| `nums = [4, 4, 1, 3, 1, 3, 2, 2, 5, 5, 1, 5, 2, 1, 2, 3, 5, 4], k = 2` | `2` | only the 1s can pair |

**Common wrong turn here:** testing only distinct values, where the self-pairing bug is invisible.

## If you got stuck
- **At step 3:** a comprehension gap. For each value, ask which value it can pair with (only k − x); write the counts of each class.
- **At step 5:** the real algorithmic difficulty. Once the partner is fixed, it is Two Sum's complement lookup with counts instead of indices.
- **At step 7:** an implementation problem. Check for the partner before recording `x`; test `[3, 1, 3, 4, 3]` with k = 6.
