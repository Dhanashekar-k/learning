# 69. Sqrt(x): model 7-step loop

[LeetCode 69](https://leetcode.com/problems/sqrtx/) · Day 10, optional · Tools allowed: Days 1 to 10 (binary search on boundaries, Day 10)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ x ≤ 2^31 − 1 [Likely].
- A linear search is up to 46341 steps; binary search about 31 [Certain].

**Common wrong turn here:** using x ** 0.5 and rounding, which the problem forbids and which can be off by one for large x.

## 2. Contract
- **Input:** x.
- **Output:** ⌊√x⌋ [Certain].
- **Edge cases the output must handle:**
  - x = 0 and x = 1;
  - perfect squares;
  - x just below a perfect square.

**Common wrong turn here:** rounding to the nearest integer.

## 3. Brute force
Increase r while (r + 1)^2 ≤ x. Time O(√x), space O(1) [Certain].

**Common wrong turn here:** starting r at 1 for x = 0.

## 4. Target complexity
O(log x) [Certain].

**Common wrong turn here:** Newton's method is also fine; binary search is the Day 10 tool.

## 5. Redundancy
> Stepping r by one tests every candidate, though r^2 ≤ x is a monotone condition in r, so binary search finds the last r satisfying it.

**Common wrong turn here:** not naming the monotone condition.

## 6. Tool and invariant
> Answer in [lo, hi]: if mid^2 ≤ x then lo = mid, else hi = mid − 1; use the upper middle to avoid an infinite loop.

**Common wrong turn here:** lower middle with lo = mid, which loops forever when hi = lo + 1.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo, hi = 0, x.
2. Binary search for the last mid with mid · mid ≤ x.
3. Return lo.

| Input | Expected | What it catches |
|---|---|---|
| `x = 4` | `2` | perfect square |
| `x = 8` | `2` | round down |
| `x = 0` | `0` | zero |
| `x = 1` | `1` | one |
| `x = 2147395599` | `46339` | large non-square |

**Common wrong turn here:** no x = 0 test.

## If you got stuck
- **At step 3:** a comprehension gap. Why is ⌊√8⌋ = 2?
- **At step 5:** the real algorithmic difficulty. What condition on r is monotone?
- **At step 7:** an implementation problem. Upper middle when lo = mid.
