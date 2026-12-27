# 1012. Numbers With Repeated Digits: model 7-step loop

[LeetCode 1012](https://leetcode.com/problems/numbers-with-repeated-digits/) · Day 44, optional · Tools allowed: Days 1 to 44 (digit DP, Day 44)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^9 [Likely].
- Count the complement (all digits distinct) with permutations: O(L · 10) [Certain].

**Common wrong turn here:** counting repeated-digit numbers directly (overlapping cases).

## 2. Contract
- **Input:** n.
- **Output:** how many numbers in [1, n] have at least one repeated digit [Certain].
- **Edge cases the output must handle:**
  - n < 11 (0);
  - n = 1000;
  - n with a repeat in its own prefix.

**Common wrong turn here:** counting 0 as a number.

## 3. Brute force
Check every number from 1 to n. Time O(n log n), space O(1) [Certain].

**Common wrong turn here:** checking adjacent repeats only.

## 4. Target complexity
O(L · 10) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Checking numbers one by one ignores that distinct-digit numbers are counted by falling factorials: shorter lengths in closed form, and length L by a tight walk over n + 1's digits.

**Common wrong turn here:** not naming the complement count.

## 6. Tool and invariant
> Counting distinct-digit numbers below n + 1: shorter lengths give 9 · P(9, l − 1); at position i of the walk each unused smaller digit adds P(9 − i, L − i − 1); stop when a digit repeats in the prefix.

**Common wrong turn here:** allowing a leading zero.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Count distinct-digit numbers < n + 1.
2. Answer = n − that count.
3. Return it.

| Input | Expected | What it catches |
|---|---|---|
| `n = 20` | `1` | 11 |
| `n = 100` | `10` | two-digit repeats and 100 |
| `n = 1000` | `262` | three digits |
| `n = 1` | `0` | smallest |

**Common wrong turn here:** no n = 1 test.

## If you got stuck
- **At step 3:** a comprehension gap. List the repeats up to 100.
- **At step 5:** the real algorithmic difficulty. Which numbers are easier to count?
- **At step 7:** an implementation problem. Walk the digits of n + 1.
