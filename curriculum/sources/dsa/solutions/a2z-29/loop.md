# Kadane's Algorithm: model 7-step loop

[Kadane's Algorithm (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/kadanes-algorithm-1587115620/1) · Day 6, optional · Tools allowed: Days 1 to 6 (prefix sums and difference arrays, Day 6; hash maps, Day 3); Kadane's running form gets its own lesson on Day 30

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: the maximum sum of a non-empty contiguous subarray; signature `maxSubarraySum(self, arr)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5; values within ±10^4 [Unclear].
- All subarrays is O(n^2); one pass is O(n) [Certain].

**Common wrong turn here:** returning 0 for an all-negative array (the subarray must be non-empty).

## 2. Contract
- **Input:** `arr`.
- **Output:** the largest sum of a non-empty contiguous subarray [Certain].
- **Edge cases the output must handle:**
  - all negative (the largest element);
  - one element;
  - the whole array.

**Common wrong turn here:** allowing the empty subarray.

## 3. Brute force
Every subarray sum by extending each start. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** recomputing each sum from scratch (O(n^3)).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** divide and conquer, O(n log n).

## 5. Redundancy
> Extending each start recomputes overlapping sums, though the best subarray ending at j is max over i of P[j] − P[i], which is P[j] minus the smallest earlier prefix sum.

**Common wrong turn here:** not naming the minimum earlier prefix.

## 6. Tool and invariant
> Scan j with the running prefix P and the smallest earlier prefix low (starting at 0 for the empty prefix); candidate = P − low; update low after using it.

**Common wrong turn here:** updating low before computing the candidate, which allows an empty subarray.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. P = 0, low = 0, best = −∞.
2. For each x: P += x; best = max(best, P − low); low = min(low, P).
3. Return best.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [2, 3, -8, 7, -1, 2, 3]` | `11` | the ordinary case |
| `arr = [-2, -4]` | `-2` | all negative |
| `arr = [5, 4, 1, 7, 8]` | `25` | whole array |
| `arr = [-1]` | `-1` | one element |

**Common wrong turn here:** no all-negative test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the best subarray of the first test.
- **At step 5:** the real algorithmic difficulty. How does a prefix sum express every subarray ending at j?
- **At step 7:** an implementation problem. Use low before updating it.
