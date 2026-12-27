# 233. Number of Digit One: model 7-step loop

[LeetCode 233](https://leetcode.com/problems/number-of-digit-one/) · Day 44, optional · Tools allowed: Days 1 to 44 (digit DP, Day 44)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ n ≤ 10^9 [Likely].
- Per-position counting is O(log n) [Certain].

**Common wrong turn here:** counting numbers that contain a 1 (11 has two ones).

## 2. Contract
- **Input:** n.
- **Output:** the total number of digit 1s in 0..n [Certain].
- **Edge cases the output must handle:**
  - n = 0;
  - n with a 0 digit;
  - n with a 1 digit (partial block).

**Common wrong turn here:** treating each position's count as n // 10.

## 3. Brute force
Count ones in every number up to n. Time O(n log n), space O(1) [Certain].

**Common wrong turn here:** starting at 1 and forgetting 0 (harmless) or stopping at n − 1.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Counting number by number ignores that, at each decimal position, ones appear in full blocks of size p for every higher prefix, plus a partial block decided by the current digit.

**Common wrong turn here:** not naming the per-position count.

## 6. Tool and invariant
> At position p (1, 10, 100, …) with high = n // (10p), cur = n // p % 10, low = n % p: ones there = high · p + (0 if cur = 0, low + 1 if cur = 1, p if cur ≥ 2).

**Common wrong turn here:** the cur = 1 case.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. p = 1.
2. While p ≤ n: add the position count; p *= 10.
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `n = 13` | `6` | the ordinary case |
| `n = 0` | `0` | zero |
| `n = 1` | `1` | one |
| `n = 100` | `21` | round number |

**Common wrong turn here:** no round-number test.

## If you got stuck
- **At step 3:** a comprehension gap. Count the ones in the units place up to 13.
- **At step 5:** the real algorithmic difficulty. How many full blocks of ten does a position see?
- **At step 7:** an implementation problem. Handle cur = 0, 1, ≥ 2.
