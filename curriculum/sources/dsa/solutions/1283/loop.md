# 1283. Find the Smallest Divisor Given a Threshold: model 7-step loop

[LeetCode 1283](https://leetcode.com/problems/find-the-smallest-divisor-given-a-threshold/) · Day 11, optional · Tools allowed: Days 1 to 11 (binary search on the answer, Day 11)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 5·10^4; values 1 to 10^6; n ≤ threshold ≤ 10^6 [Likely].
- Trying every divisor up to 10^6 is 5·10^10 operations; binary search needs about 20 passes [Certain].

**Common wrong turn here:** floor division instead of ceiling division.

## 2. Contract
- **Input:** `nums`, `threshold`.
- **Output:** the smallest positive d with Σ ceil(nums[i] / d) ≤ threshold [Certain].
- **Edge cases the output must handle:**
  - threshold == n (d = max(nums));
  - d = 1 works;
  - one element.

**Common wrong turn here:** returning the sum instead of the divisor.

## 3. Brute force
Try d = 1, 2, … until the sum fits. Time O(max · n), space O(1) [Certain].

**Common wrong turn here:** starting at d = 0.

## 4. Target complexity
O(n log max) [Certain].

**Common wrong turn here:** nothing faster in general.

## 5. Redundancy
> Trying divisors one by one repeats the sum for each d, though the sum is non-increasing in d, so binary search finds the first d whose sum fits.

**Common wrong turn here:** not naming the monotone sum.

## 6. Tool and invariant
> The answer is in [lo, hi] with lo = 1 and hi = max(nums) (where every term is 1, so the sum is n ≤ threshold); halve on 'sum(d) ≤ threshold'.

**Common wrong turn here:** hi = threshold, which is valid but a weaker bound.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo, hi = 1, max(nums).
2. Binary search the first d with Σ ceil ≤ threshold.
3. Return lo.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 5, 9], threshold = 6` | `5` | the ordinary case |
| `nums = [44, 22, 33, 11, 1], threshold = 5` | `44` | threshold equals n |
| `nums = [2, 3], threshold = 10` | `1` | d = 1 |
| `nums = [19], threshold = 5` | `4` | one element |

**Common wrong turn here:** no 'threshold equals n' test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute the sum for d = 4 and d = 5 in the first test.
- **At step 5:** the real algorithmic difficulty. How does the sum change as d grows?
- **At step 7:** an implementation problem. Ceiling division: (x + d − 1) // d.
