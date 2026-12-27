# 974. Subarray Sums Divisible by K: model 7-step loop

[LeetCode 974](https://leetcode.com/problems/subarray-sums-divisible-by-k/) · Day 6, optional · Tools allowed: Days 1 to 6 (prefix sums and difference arrays, Day 6; hash maps, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 3·10^4; values within ±10^4; 2 ≤ k ≤ 10^4 [Likely].
- All subarrays is 4.5·10^8: too slow; prefix remainders are O(n) [Certain].

**Common wrong turn here:** using the language's remainder on negative sums without normalising (Python's % already returns 0..k − 1).

## 2. Contract
- **Input:** `nums`, k.
- **Output:** the number of non-empty subarrays whose sum is divisible by k [Certain].
- **Edge cases the output must handle:**
  - negative values;
  - no qualifying subarray;
  - every element divisible by k.

**Common wrong turn here:** counting only subarrays with sum exactly k.

## 3. Brute force
Every subarray sum by extending each start. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** recomputing each subarray sum from scratch (O(n^3)).

## 4. Target complexity
O(n + k) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Extending every start recomputes overlapping sums, though a subarray sum P[j] − P[i] is divisible by k exactly when P[i] ≡ P[j] (mod k), so counting equal prefix remainders counts every qualifying subarray.

**Common wrong turn here:** not stating the equal-remainder condition.

## 6. Tool and invariant
> Scan with the running prefix remainder r; `seen[r]` counts earlier prefixes (including the empty prefix, remainder 0) with the same remainder; each adds seen[r] subarrays.

**Common wrong turn here:** forgetting the empty prefix, which misses subarrays that start at index 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. seen = {0: 1}, p = 0.
2. For each x: p = (p + x) % k; total += seen[p]; seen[p] += 1.
3. Return total.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [4, 5, 0, -2, -3, 1], k = 5` | `7` | the ordinary case |
| `nums = [5], k = 9` | `0` | none |
| `nums = [-1, 2, 9], k = 2` | `2` | negatives |
| `nums = [3, 3, 3], k = 3` | `6` | all divisible |

**Common wrong turn here:** no negative-values test.

## If you got stuck
- **At step 3:** a comprehension gap. List the qualifying subarrays of [3, 3, 3].
- **At step 5:** the real algorithmic difficulty. When is P[j] − P[i] divisible by k?
- **At step 7:** an implementation problem. Seed the map with remainder 0.
