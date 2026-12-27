# 1004. Max Consecutive Ones III: model 7-step loop

[LeetCode 1004](https://leetcode.com/problems/max-consecutive-ones-iii/) · Day 5, core · Tools allowed: Days 1 to 5 (variable-size sliding window).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; values 0 or 1; 0 ≤ k ≤ n [Likely].
- O(n^2) = 5·10^9 is too slow; O(n) fits [Certain].

**Common wrong turn here:** thinking about which zeros to flip; the window question "longest stretch with at most k zeros" avoids choosing.

## 2. Contract
- **Input:** a list `nums` of 0s and 1s and an integer `k`.
- **Output:** the length of the longest run of 1s possible after flipping at most k zeros [Certain].
- **Edge cases the output must handle:**
  - k = 0: the longest existing run of 1s;
  - k at least the number of zeros: n;
  - all zeros with k = 0: 0;
  - a single element.

**Common wrong turn here:** forcing exactly k flips.

## 3. Brute force
For each start, extend while the number of zeros in the window is at most k; keep the longest. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** trying every subset of zeros to flip, which is exponential.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** prefix sums plus binary search (O(n log n)) as the first idea; fine, but heavier than needed.

## 5. Redundancy
> The brute force restarts from every left edge, though a window with too many zeros can only become valid again by moving its left edge right, never left.

**Common wrong turn here:** saying "it counts zeros repeatedly" without the monotone argument that removes the restarts.

## 6. Tool and invariant
> A window `[l, r]` and its zero count: after adding `nums[r]`, advance `l` while the window holds more than k zeros; then `[l, r]` is the longest window ending at `r` with at most k zeros, which is exactly a run of 1s after flipping them.

**Common wrong turn here:** decrementing the zero count whenever `l` moves, instead of only when the element leaving is a zero.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `l = zeros = best = 0`.
2. For each `r`: if `nums[r] == 0`, increment `zeros`.
3. While `zeros > k`: if `nums[l] == 0`, decrement `zeros`; advance `l`.
4. `best = max(best, r − l + 1)`; return it.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], k = 2` | `6` | the ordinary case |
| `nums = [0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], k = 3` | `10` | a long window in the middle |
| `nums = [0, 0, 0], k = 0` | `0` | nothing to flip, no ones |
| `nums = [1, 1, 1], k = 0` | `3` | no zeros at all |
| `nums = [0], k = 1` | `1` | flip the only element |
| `nums = [1, 0, 1], k = 1` | `3` | k covers every zero |

**Common wrong turn here:** testing only with k ≥ 1; k = 0 exercises the shrink loop on every zero.

## If you got stuck
- **At step 3:** a comprehension gap. Rephrase: after flips, the answer is a window; which windows can become all 1s? Those with at most k zeros.
- **At step 5:** the real algorithmic difficulty. Once you have the rephrasing, the window's validity (zeros ≤ k) is monotone, so the left edge only moves right.
- **At step 7:** an implementation problem. Decrement the zero count only for zeros leaving, and use `while`.
