# Subarrays with K Different Integers: model 7-step loop

[Subarrays with K Different Integers (LeetCode 992, Striver A2Z item)](https://leetcode.com/problems/subarrays-with-k-different-integers/) · Day 5, optional · Tools allowed: Days 1 to 5 (sliding window, Day 5)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 2·10^4; 1 ≤ nums[i], k ≤ n [Likely].
- All subarrays O(n^2) = 4·10^8: too slow; two windows give O(n) [Certain].

**Common wrong turn here:** a single window, which cannot count 'exactly k' directly.

## 2. Contract
- **Input:** `nums`, k.
- **Output:** the number of subarrays with exactly k distinct values [Certain].
- **Edge cases the output must handle:**
  - k = 1;
  - k larger than the distinct values (0);
  - all equal values.

**Common wrong turn here:** counting distinct subarrays by content.

## 3. Brute force
For every start, extend and count distinct values; add 1 whenever the count equals k (stop once it exceeds k). Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** not stopping after exceeding k.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** O(n log n) with sorted structures.

## 5. Redundancy
> The brute force recounts overlapping subarrays, though exactly(k) = atMost(k) − atMost(k − 1), and atMost(k) for every end is one sliding window.

**Common wrong turn here:** not naming the atMost subtraction.

## 6. Tool and invariant
> atMost(K): for each end r, after shrinking until at most K distinct, all r − l + 1 subarrays ending at r qualify.

**Common wrong turn here:** computing atMost(k) − atMost(k + 1).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Write atMost(K) with a window.
2. Return atMost(k) − atMost(k − 1).
3. atMost(0) is 0.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 1, 2, 3], k = 2` | `7` | the ordinary case |
| `nums = [1, 2, 1, 3, 4], k = 3` | `3` | k = 3 |
| `nums = [1, 1, 1], k = 1` | `6` | all equal |
| `nums = [1, 2], k = 3` | `0` | k too large |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. List the subarrays with 2 distinct values in the first test.
- **At step 5:** the real algorithmic difficulty. How does 'at most' help count 'exactly'?
- **At step 7:** an implementation problem. Subtract atMost(k − 1).
