# 526. Beautiful Arrangement: model 7-step loop

[LeetCode 526](https://leetcode.com/problems/beautiful-arrangement/) · Day 43 · Tools allowed: Days 1 to 43 (backtracking, Day 19; bitmask DP, Day 43).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 15 [Likely].
- 15! ≈ 1.3·10^12 permutations is impossible; bitmask DP is O(n · 2^n) ≈ 5·10^5 [Certain].

**Common wrong turn here:** generating all permutations and filtering.

## 2. Contract
- **Input:** n.
- **Output:** the number of permutations of 1..n where, for every position i (1-indexed), perm[i] is divisible by i or i is divisible by perm[i] [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - small n where every permutation of a few elements works;
  - the largest n.

**Common wrong turn here:** 0-indexed positions, which make every number divisible by position 0.

## 3. Brute force
Try every permutation and check every position. Time O(n! · n), space O(n) [Certain].

**Common wrong turn here:** checking only perm[i] % i == 0.

## 4. Target complexity
O(n · 2^n) [Certain].

**Common wrong turn here:** pruned backtracking without memoisation, fine for 15 but not obviously bounded.

## 5. Redundancy
> Permutations that place the same set of numbers in the first k positions lead to identical futures, so the count of ways to complete depends only on the set used (a bitmask), and position k + 1 is its size.

**Common wrong turn here:** "permutations share prefixes" without collapsing prefixes to sets.

## 6. Tool and invariant
> `ways[mask]` = number of valid ways to fill positions 1..popcount(mask) using exactly the numbers in mask; extend with each unused number x valid at position popcount(mask) + 1.

**Common wrong turn here:** taking the position from the loop counter instead of the mask's popcount.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `ways = [0] · 2^n`, `ways[0] = 1`.
2. For each mask in increasing order with position p = popcount + 1, for each unused x valid at p, add to ways[mask | bit(x)].
3. Return ways[full].

| Input | Expected | What it catches |
|---|---|---|
| `n = 2` | `2` | the ordinary case |
| `n = 1` | `1` | smallest |
| `n = 3` | `3` | some permutations fail |
| `n = 4` | `8` | more constraints |
| `n = 6` | `36` | larger n |

**Common wrong turn here:** testing only n ≤ 2, where everything works.

## If you got stuck
- **At step 3:** a comprehension gap. List the beautiful permutations of 1..3.
- **At step 5:** the real algorithmic difficulty. Which information about a prefix matters for the rest?
- **At step 7:** an implementation problem. Position = number of used values + 1.
