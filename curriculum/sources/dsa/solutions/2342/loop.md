# 2342. Max Sum of a Pair With Equal Sum of Digits: model 7-step loop

[LeetCode 2342](https://leetcode.com/problems/max-sum-of-a-pair-with-equal-sum-of-digits/) · Day 15, mixed (unlabelled practice) · Best tool: a hash map keyed by digit sum, taught on Day 3.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; values from 1 to 10^9 [Likely].
- All pairs is about 5·10^9: too slow. Digit sums are at most 81 (nine 9s), so there are few distinct keys; O(n · digits) is the target [Certain].

**Common wrong turn here:** sorting by digit sum and comparing neighbours only, which misses that the best pair in a group is its two largest values.

## 2. Contract
- **Input:** `nums`.
- **Output:** the largest `nums[i] + nums[j]` over pairs `i ≠ j` whose digit sums are equal, or −1 if no such pair exists [Certain].
- **Edge cases the output must handle:**
  - no two numbers share a digit sum (−1);
  - one element (−1);
  - equal values (allowed: different indices);
  - many numbers in one group.

**Common wrong turn here:** pairing an element with itself.

## 3. Brute force
Check every pair with equal digit sums. Time O(n^2 · d), space O(1) [Certain].

**Common wrong turn here:** recomputing digit sums inside the double loop without noting the cost.

## 4. Target complexity
O(n · d) with d ≤ 10 digits [Certain].

**Common wrong turn here:** storing every value per group and sorting, which works but does extra work.

## 5. Redundancy
> The brute force pairs every two numbers, though within a group of equal digit sums only the largest value seen so far can be the best partner for a new number.

**Common wrong turn here:** "too many pairs" without saying which partner matters.

## 6. Tool and invariant
> Scan once with `best[s]` = the largest value seen with digit sum s; for each x with digit sum s, if `best[s]` exists, offer `best[s] + x` as an answer, then set `best[s] = max(best[s], x)`.

**Common wrong turn here:** updating `best[s]` before forming the pair, which pairs x with itself.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `best = {}`, `ans = −1`.
2. For each x: compute s; if s in best, `ans = max(ans, best[s] + x)`; `best[s] = max(best.get(s, 0), x)`.
3. Return `ans`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [18, 43, 36, 13, 7]` | `54` | the ordinary case |
| `nums = [10, 12, 19, 14]` | `-1` | no shared digit sum |
| `nums = [5]` | `-1` | one element |
| `nums = [5, 5]` | `10` | equal values at different indices |
| `nums = [9, 18, 27, 90]` | `117` | one large group |
| `nums = [1000000000, 1]` | `1000000001` | large values |

**Common wrong turn here:** testing only inputs that have an answer.

## If you got stuck
- **At step 3:** a comprehension gap. Write each number's digit sum next to it for the first test.
- **At step 5:** the real algorithmic difficulty here is small: group by digit sum and keep the maximum per group.
- **At step 7:** an implementation problem. Pair first, then update the group's maximum.
