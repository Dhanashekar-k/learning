# 152. Maximum Product Subarray: model 7-step loop

[LeetCode 152](https://leetcode.com/problems/maximum-product-subarray/) · Day 30 · Tools allowed: Days 1 to 30 (Kadane-style DP, Day 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 2·10^4; −10 ≤ nums[i] ≤ 10; every prefix and suffix product fits a 32-bit integer [Likely].
- O(n^2) is 4·10^8: too slow in Python. O(n) [Certain].

**Common wrong turn here:** copying Kadane with one running value, which loses the case where a negative turns the smallest product into the largest.

## 2. Contract
- **Input:** `nums`.
- **Output:** the largest product of a non-empty contiguous subarray [Certain].
- **Edge cases the output must handle:**
  - zeros, which split the array;
  - an odd number of negatives;
  - a single negative element.

**Common wrong turn here:** returning 1 (the empty product) for input like [−2].

## 3. Brute force
For every start, extend with a running product. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** taking logarithms, which fails on zeros and negatives.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** splitting on zeros and counting negatives with case analysis, which works but is easy to get wrong.

## 5. Redundancy
> For each end the brute force tries every start, though the best product ending at i comes from nums[i] alone or nums[i] times the largest or the smallest product ending at i − 1, so two values per end suffice.

**Common wrong turn here:** keeping only the maximum ending at i − 1.

## 6. Tool and invariant
> Track `hi` and `lo`, the largest and smallest products of subarrays ending at the current index: `hi, lo = max(x, hi·x, lo·x), min(x, hi·x, lo·x)`; the answer is the largest `hi` seen.

**Common wrong turn here:** updating `hi` first and then using the new `hi` to compute `lo`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `hi = lo = best = nums[0]`.
2. For each later x: compute both candidates from the old values, update `hi`, `lo`, `best`.
3. Return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [2, 3, -2, 4]` | `6` | the ordinary case |
| `nums = [-2, 0, -1]` | `0` | a zero splits |
| `nums = [-2]` | `-2` | one negative |
| `nums = [-2, 3, -4]` | `24` | two negatives multiply |
| `nums = [-1, -2, -3, 0]` | `6` | odd count of negatives |

**Common wrong turn here:** no test where the smallest product becomes the largest.

## If you got stuck
- **At step 3:** a comprehension gap. Compute every subarray product of [−2, 3, −4].
- **At step 5:** the real algorithmic difficulty. Why must you also remember the most negative product?
- **At step 7:** an implementation problem. Compute new hi and lo from the old pair simultaneously.
