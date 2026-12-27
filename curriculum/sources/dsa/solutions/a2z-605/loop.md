# Largest Subarray with Sum 0: model 7-step loop

[Largest Subarray with Sum 0 (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/largest-subarray-with-0-sum/1) · Day 6, optional · Tools allowed: Days 1 to 6 (prefix sums and difference arrays, Day 6; hash maps, Day 3)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `maxLen(self, arr)` returning the length of the longest subarray with sum 0, or 0 [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5; values within ±1000 [Unclear].
- Prefix sums with first occurrences are O(n) [Certain].

**Common wrong turn here:** a sliding window, which fails with negative values.

## 2. Contract
- **Input:** `arr`.
- **Output:** the maximum length of a zero-sum subarray, or 0 [Certain].
- **Edge cases the output must handle:**
  - no zero-sum subarray (0);
  - the whole array sums to 0;
  - a single 0 element.

**Common wrong turn here:** counting zero-sum subarrays.

## 3. Brute force
Every subarray sum by extending each start. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** returning at the first zero sum found.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** sorting prefix sums and comparing neighbours (works, O(n log n)).

## 5. Redundancy
> Extending each start recomputes overlapping sums, though a subarray sums to 0 exactly when two prefix sums are equal, and the first occurrence of each prefix value gives the longest one.

**Common wrong turn here:** not stating the equal-prefix condition.

## 6. Tool and invariant
> first[p] holds the earliest prefix index with sum p (first[0] = 0); at each j the candidate is j − first[P[j]] when P[j] has been seen.

**Common wrong turn here:** seeding first without the empty prefix.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. first = {0: 0}, P = 0.
2. For each j: P += arr[j − 1]; compare with first.get(P); record P if new.
3. Return best.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [15, -2, 2, -8, 1, 7, 10, 23]` | `5` | the ordinary case |
| `arr = [2, 10, 4]` | `0` | none |
| `arr = [1, 0, -1]` | `3` | whole array |
| `arr = [0]` | `1` | single zero |

**Common wrong turn here:** no single-zero test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the zero-sum subarray of length 5.
- **At step 5:** the real algorithmic difficulty. What do two equal prefix sums tell you?
- **At step 7:** an implementation problem. Seed the empty prefix.
