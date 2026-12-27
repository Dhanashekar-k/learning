# 525. Contiguous Array: model 7-step loop

[LeetCode 525](https://leetcode.com/problems/contiguous-array/) · Day 6, core · Tools allowed: Days 1 to 6 (prefix sums with a hash map).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; values 0 or 1 [Likely].
- O(n^2) = 5·10^9 is too slow; O(n) fits [Certain].
- The running balance (+1 for a 1, −1 for a 0) stays within [−n, n], so an array can replace the hash map [Certain].

**Common wrong turn here:** trying a sliding window; "equal counts" is not monotone in the window's length.

## 2. Contract
- **Input:** a list `nums` of 0s and 1s.
- **Output:** the length of the longest contiguous subarray with as many 0s as 1s; 0 if none [Certain].
- **Edge cases the output must handle:**
  - the answer starting at index 0;
  - no balanced subarray (all equal values): 0;
  - the whole array balanced;
  - a single element: 0.

**Common wrong turn here:** returning the number of such subarrays instead of the longest length.

## 3. Brute force
For each start, extend to the right tracking zeros and ones; record the longest balanced window. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** comparing the counts only at the end of each start's scan instead of at every extension.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** assuming a balanced subarray must be centred somewhere special; any two equal prefix balances define one.

## 5. Redundancy
> The brute force recounts zeros and ones for every start, though with 0 counted as −1 a balanced subarray is exactly a pair of equal prefix balances, so each end only needs the earliest index where its balance first appeared.

**Common wrong turn here:** keeping the latest index of each balance, which produces the shortest balanced subarray instead of the longest.

## 6. Tool and invariant
> A map from each balance value to the first index where it occurred, starting with balance 0 at index −1 (the empty prefix); at index i, if the balance was seen before at j, then `nums[j + 1 .. i]` is balanced and has length `i − j`, the longest such ending at i.

**Common wrong turn here:** starting the map without `{0: −1}`, which misses balanced subarrays that start at index 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `first = {0: -1}`, `bal = 0`, `best = 0`.
2. For each i: `bal += 1` if `nums[i] == 1` else `bal -= 1`.
3. If `bal` is in `first`, `best = max(best, i − first[bal])`; otherwise `first[bal] = i`.
4. Return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [0, 1]` | `2` | balanced from index 0 |
| `nums = [0, 1, 0]` | `2` | the ordinary case |
| `nums = [0, 0, 1, 0, 0, 0, 1, 1]` | `6` | a long balanced stretch at the end |
| `nums = [1, 1, 1]` | `0` | no balanced subarray |
| `nums = [0]` | `0` | a single element |
| `nums = [0, 0, 1, 1, 0, 1]` | `6` | the whole array |

**Common wrong turn here:** overwriting `first[bal]` on every visit, which shortens the answer.

## If you got stuck
- **At step 3:** a comprehension gap. Mark every balanced subarray of `[0, 1, 0]` by hand.
- **At step 5:** the real algorithmic difficulty. The lesson's cue: "equal number of 0s and 1s, treat 0 as −1 and look for sum 0". Sum 0 between two indices means equal prefix sums.
- **At step 7:** an implementation problem. `{0: −1}`, and store only the first index of each balance.
