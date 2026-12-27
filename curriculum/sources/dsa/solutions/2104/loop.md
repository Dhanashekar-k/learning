# 2104. Sum of Subarray Ranges: model 7-step loop

[LeetCode 2104](https://leetcode.com/problems/sum-of-subarray-ranges/) · Day 47 (simulation) · Tools allowed: Days 1 to 47 (monotonic stack contribution counting, Day 9).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 1000; values within ±10^9 [Likely].
- Recomputing max and min per subarray is O(n^3) = 10^9: too slow. Extending each start with running max and min is O(n^2) = 10^6; contribution counting is O(n) [Certain].

**Common wrong turn here:** O(n^3) with max() and min() on slices.

## 2. Contract
- **Input:** `nums`.
- **Output:** the sum over all non-empty subarrays of (max − min) [Certain].
- **Edge cases the output must handle:**
  - n = 1 (0);
  - duplicates (ties for max or min);
  - negative values.

**Common wrong turn here:** double-counting tied maxima in contribution counting.

## 3. Brute force
Every subarray, max − min from scratch. Time O(n^3), space O(1) [Certain].

**Common wrong turn here:** skipping length-1 subarrays (they add 0, harmless, but count them consistently).

## 4. Target complexity
O(n^2) is enough; O(n) with monotonic stacks [Certain].

**Common wrong turn here:** segment trees for range max per subarray.

## 5. Redundancy
> Each subarray's max and min are recomputed from scratch, though Σ(max − min) = Σ max − Σ min, and each element is the max of exactly (left span) × (right span) subarrays, found with a monotonic stack.

**Common wrong turn here:** "subarrays overlap" without splitting the sum.

## 6. Tool and invariant
> For each i, left = distance to the previous element > nums[i] and right = distance to the next element ≥ nums[i] (one strict, one non-strict, so tied maxima pick one owner); i is the designated max of left · right subarrays; same for min with reversed comparisons.

**Common wrong turn here:** strict comparisons on both sides, which drops subarrays with tied maxima.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. A helper that sums "value × left × right" using a monotonic stack with a sentinel pass.
2. Call it for max and for min (on negated values).
3. Return Σ max − Σ min.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3]` | `4` | the ordinary case |
| `nums = [1, 3, 3]` | `4` | ties |
| `nums = [4, -2, -3, 4, 1]` | `59` | negatives |
| `nums = [5]` | `0` | one element |
| `nums = [2, 2, 2]` | `0` | all equal |

**Common wrong turn here:** no tie test.

## If you got stuck
- **At step 3:** a comprehension gap. List all six subarrays of [1, 2, 3].
- **At step 5:** the real algorithmic difficulty. Split the sum into Σ max − Σ min.
- **At step 7:** an implementation problem. One strict and one non-strict comparison.
