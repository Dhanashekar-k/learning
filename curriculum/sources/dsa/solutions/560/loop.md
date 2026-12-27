# 560. Subarray Sum Equals K: model 7-step loop

[LeetCode 560](https://leetcode.com/problems/subarray-sum-equals-k/) · Day 6, core · Tools allowed: Days 1 to 6 (prefix sums combined with a hash map).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 2·10^4; values in [-1000, 1000]; k in [-10^7, 10^7] [Likely].
- O(n^2) = 2·10^8 additions is too slow in Python; O(n) fits [Likely].
- Negative values are allowed, which rules out a sliding window: growing a window can lower its sum [Certain].

**Common wrong turn here:** reaching for Day 5's sliding window because the problem says "subarray"; negatives break its monotonicity.

## 2. Contract
- **Input:** a list `nums` and an integer `k`.
- **Output:** the number of contiguous, non-empty subarrays whose sum is exactly k [Certain].
- **Edge cases the output must handle:**
  - subarrays starting at index 0;
  - k = 0 with zeros in the array (many overlapping answers);
  - negative values that make a later prefix equal an earlier one;
  - no subarray at all.

**Common wrong turn here:** counting the empty subarray when k = 0.

## 3. Brute force
For each start, extend to the right with a running sum and count every time it equals k. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** stopping the inner loop at the first match; later extensions can match again (zeros, negatives).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting prefix sums and binary-searching, which loses the "earlier prefix only" order.

## 5. Redundancy
> For each end position the brute force recomputes the sums of all its starts, though each of those sums is the current prefix sum minus an earlier one, so it only needs to know how many earlier prefixes equal the current prefix minus k.

**Common wrong turn here:** naming the waste as "recomputing sums" (a running sum already fixes that) instead of "scanning all starts".

## 6. Tool and invariant
> A map from prefix-sum value to how many times it has occurred among the prefixes ending strictly before the current position, initialised with `{0: 1}` for the empty prefix; adding `count[prefix − k]` at each position counts every subarray ending there.

**Common wrong turn here:** inserting the current prefix before looking up, which counts the empty subarray when k = 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `count = {0: 1}`, `prefix = 0`, `total = 0`.
2. For each `x`: `prefix += x`; `total += count.get(prefix − k, 0)`; then `count[prefix] += 1`.
3. Return `total`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 1, 1], k = 2` | `2` | the ordinary case |
| `nums = [1, 2, 3], k = 3` | `2` | a match starting at index 0 needs `{0: 1}` |
| `nums = [1, -1, 1], k = 1` | `3` | negatives: a window would miss one |
| `nums = [0, 0, 0], k = 0` | `6` | zeros, k = 0: every non-empty subarray |
| `nums = [1], k = 0` | `0` | the empty subarray must not count |
| `nums = [-1, -1, 1], k = 0` | `1` | a negative prefix repeats |

**Common wrong turn here:** forgetting `{0: 1}`, which misses every subarray that starts at index 0.

## If you got stuck
- **At step 3:** a comprehension gap. List the three subarrays of `[1, -1, 1]` with sum 1 by hand; this is the lesson's derive task.
- **At step 5:** the real algorithmic difficulty. Write each hit as `pre[j] − pre[i] = k`; then for a fixed `j` you need how many `i < j` have `pre[i] = pre[j] − k`, which is a counting lookup.
- **At step 7:** an implementation problem. `{0: 1}` first; look up before you insert.
