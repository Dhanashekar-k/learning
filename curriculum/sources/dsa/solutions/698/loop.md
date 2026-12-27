# 698. Partition to K Equal Sum Subsets: model 7-step loop

[LeetCode 698](https://leetcode.com/problems/partition-to-k-equal-sum-subsets/) · Day 43 · Tools allowed: Days 1 to 43 (bitmask DP, Day 43; backtracking, Day 19).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ k ≤ n ≤ 16; 1 ≤ nums[i] ≤ 10^4 [Likely].
- k^n assignments is up to 16^16; bitmask DP is O(n · 2^n) ≈ 10^6 [Certain].

**Common wrong turn here:** greedily filling one bucket at a time with the largest remaining numbers, which can fail.

## 2. Contract
- **Input:** `nums`, k.
- **Output:** `True` if nums can be split into k non-empty groups with equal sums [Certain].
- **Edge cases the output must handle:**
  - total not divisible by k;
  - an element larger than total / k;
  - k = 1.

**Common wrong turn here:** forgetting the "element larger than target" early exit, which costs time but not correctness.

## 3. Brute force
Assign each element to one of k buckets in every possible way and check the sums. Time O(k^n · n), space O(n) [Certain].

**Common wrong turn here:** counting bucket permutations as different solutions (harmless for a yes/no answer, but slow).

## 4. Target complexity
O(n · 2^n) time, O(2^n) space [Certain].

**Common wrong turn here:** a DP over (bucket, sum) per bucket, which does not track which elements are used.

## 5. Redundancy
> Different assignments that use the same set of elements leave the same remainder in the current bucket (the set's sum mod target), so whether the rest can be completed depends only on the used set.

**Common wrong turn here:** "assignments are many" without collapsing to the used set.

## 6. Tool and invariant
> `fill[mask]` = sum of the used elements mod target if mask is reachable by filling buckets in order without overflow, else −1; from a reachable mask, add any unused x with fill + x ≤ target.

**Common wrong turn here:** allowing a bucket to overflow and relying on the mod.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If total % k or max > total / k, return False; target = total // k.
2. `fill = [−1] · 2^n`, `fill[0] = 0`; for each reachable mask, extend with unused x that fit.
3. Return `fill[full] == 0`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [4, 3, 2, 3, 5, 2, 1], k = 4` | `True` | the ordinary case |
| `nums = [1, 2, 3, 4], k = 3` | `False` | not divisible |
| `nums = [1], k = 1` | `True` | k = 1 |
| `nums = [2, 2, 2, 2, 3, 4, 5], k = 4` | `False` | divisible but impossible |
| `nums = [1, 1, 1, 1, 2, 2, 2, 2], k = 4` | `True` | many equal elements |

**Common wrong turn here:** no divisible-but-impossible test.

## If you got stuck
- **At step 3:** a comprehension gap. Group the first test into four sums of 5.
- **At step 5:** the real algorithmic difficulty. The used set determines the partial bucket's fill.
- **At step 7:** an implementation problem. Only extend when the bucket does not overflow.
