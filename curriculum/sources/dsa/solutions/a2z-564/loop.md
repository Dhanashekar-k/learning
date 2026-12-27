# Longest subarray with sum K: model 7-step loop

[Longest subarray with sum K (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/longest-sub-array-with-sum-k0809/1) · Day 6, optional · Tools allowed: Days 1 to 6 (prefix sums and difference arrays, Day 6; hash maps, Day 3)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: values may be negative; return the length of the longest subarray summing to k, or 0; signature `longestSubarray(self, arr, k)` [Unclear]. With only non-negative values a sliding window (Day 5) also works.

## 1. Constraints
- 1 ≤ n ≤ 10^5; values within ±10^5 [Unclear].
- All subarrays is O(n^2); prefix sums with first occurrences are O(n) [Certain].

**Common wrong turn here:** a sliding window with negative values, where growing the window can lower the sum.

## 2. Contract
- **Input:** `arr`, k.
- **Output:** the maximum length of a subarray with sum k, or 0 [Certain].
- **Edge cases the output must handle:**
  - no such subarray (0);
  - the whole array;
  - zeros extending a subarray.

**Common wrong turn here:** returning the count of such subarrays.

## 3. Brute force
Every subarray sum by extending each start. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** stopping at the first match from each start (it may not be the longest).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting prefix sums.

## 5. Redundancy
> Extending each start recomputes overlapping sums, though a subarray ending at j sums to k exactly when an earlier prefix equals P[j] − k, and the earliest such prefix gives the longest one.

**Common wrong turn here:** not saying why the earliest occurrence matters.

## 6. Tool and invariant
> first[p] = smallest index i with P[i] = p (seeded first[0] = 0); for each j, if P[j] − k is in first, length j − first[P[j] − k] is a candidate; record first[P[j]] only if absent.

**Common wrong turn here:** overwriting first[p] with later indices, which shortens answers.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. first = {0: 0}, P = 0.
2. For j in 1..n: P += arr[j − 1]; check P − k; record P if new.
3. Return the best length.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [10, 5, 2, 7, 1, -10], k = 15` | `6` | the ordinary case |
| `arr = [-5, 8, -14, 2, 4, 12], k = -5` | `5` | negative target |
| `arr = [10, -10, 20, 30], k = 5` | `0` | none |
| `arr = [0, 0, 5], k = 5` | `3` | zeros extend |

**Common wrong turn here:** no 'zeros extend' test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the prefix sums of the first test.
- **At step 5:** the real algorithmic difficulty. Why does the earliest equal prefix give the longest subarray?
- **At step 7:** an implementation problem. Never overwrite a first occurrence.
