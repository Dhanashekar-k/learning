# 523. Continuous Subarray Sum: model 7-step loop

[LeetCode 523](https://leetcode.com/problems/continuous-subarray-sum/) · Day 8, mixed (unlabelled practice) · Best tool: prefix sums modulo k with a map of first positions, taught on Day 6.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; values between 0 and 10^9; the total fits in 32 bits; 1 ≤ k ≤ 2^31 − 1 [Likely].
- O(n^2) = 5·10^9 is too slow; O(n) fits [Certain].
- k can be huge, so a counting array over remainders is impossible; use a hash map [Certain].

**Common wrong turn here:** reaching for a sliding window; "multiple of k" is not monotone in the window.

## 2. Contract
- **Input:** a list `nums` and an integer `k`.
- **Output:** `True` if some contiguous subarray of length at least 2 has a sum that is a multiple of k (0 counts as a multiple) [Certain].
- **Edge cases the output must handle:**
  - a single zero (length 1 does not count);
  - two adjacent zeros (sum 0, a multiple of every k);
  - the qualifying subarray starting at index 0;
  - k larger than every prefix sum.

**Common wrong turn here:** accepting a single element that is itself a multiple of k.

## 3. Brute force
For each start, extend with a running sum and test `sum % k == 0` once the length is at least 2. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** testing length-1 subarrays.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** storing every prefix's remainder in a list and scanning it, which is still quadratic.

## 5. Redundancy
> The brute force recomputes the sum of every subarray, though a subarray's sum is a multiple of k exactly when the two prefix sums around it have the same remainder modulo k.

**Common wrong turn here:** "it adds numbers again"; a running sum fixes that and leaves the quadratic loop.

## 6. Tool and invariant
> A map from each prefix remainder to the first index where it appeared, starting with remainder 0 at index −1; when the current remainder was first seen at index j and the current index i has `i − j ≥ 2`, the subarray `j + 1 .. i` qualifies.

**Common wrong turn here:** overwriting the stored index with the latest one, which can shorten a valid gap below 2.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `first = {0: -1}`, `r = 0`.
2. For each index i: `r = (r + nums[i]) % k`; if `r` is in `first` and `i − first[r] >= 2`, return `True`; if `r` is not in `first`, store `first[r] = i`.
3. Return `False`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [23, 2, 4, 6, 7], k = 6` | `True` | the ordinary case |
| `nums = [23, 2, 6, 4, 7], k = 13` | `False` | no qualifying subarray |
| `nums = [0], k = 1` | `False` | length 1 does not count |
| `nums = [0, 0], k = 1` | `True` | sum 0 with length 2 |
| `nums = [5, 0, 0, 0], k = 3` | `True` | zeros in the middle |
| `nums = [1, 0], k = 2` | `False` | only the single 0 is a multiple |

**Common wrong turn here:** storing `first[r] = i` on every visit, which breaks `[5, 0, 0, 0]`.

## If you got stuck
- **At step 3:** a comprehension gap. Underline "at least two elements" and "0 is a multiple".
- **At step 5:** the real algorithmic difficulty. This is the Day 6 prefix idea with remainders: equal remainders mean the difference is divisible by k.
- **At step 7:** an implementation problem. `{0: -1}`, keep the first index, and check the length.
