# 70. Climbing Stairs: model 7-step loop

[LeetCode 70](https://leetcode.com/problems/climbing-stairs/) · Day 29 · Tools allowed: Days 1 to 29 (recursion, Day 15; memoisation and 1-D DP, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 45 [Likely]; the answer for n = 45 is 1,836,311,903, which fits a 32-bit signed integer [Certain].
- Plain recursion makes about 1.6^45 ≈ 2·10^9 calls: too slow. O(n) is trivial [Certain].

**Common wrong turn here:** reading n ≤ 45 as "small enough for any recursion".

## 2. Contract
- **Input:** n, the number of steps; each move climbs 1 or 2 steps.
- **Output:** the number of distinct move sequences that reach exactly step n [Certain].
- **Edge cases the output must handle:**
  - n = 1 (one way);
  - n = 2 (two ways: 1+1 and 2);
  - the largest n (no overflow in Python, but the value is large).

**Common wrong turn here:** counting sets of moves instead of sequences (1+2 and 2+1 are different).

## 3. Brute force
`ways(k) = ways(k − 1) + ways(k − 2)` with `ways(0) = ways(1) = 1`, by plain recursion. Time O(φ^n) with φ ≈ 1.618, space O(n) [Certain].

**Common wrong turn here:** base cases that make ways(2) = 1.

## 4. Target complexity
O(n) time, O(1) space [Certain]; O(log n) is possible with matrix powers but unnecessary here.

**Common wrong turn here:** reaching for the closed-form formula with floats, which needs care to round correctly.

## 5. Redundancy
> The recursion recomputes ways(k) for the same k an exponential number of times, though each value depends only on the two values below it, so computing each once from the bottom up suffices.

**Common wrong turn here:** "the recursion is slow" without naming the repeated subproblem.

## 6. Tool and invariant
> Keep the last two values: after processing step k, `a = ways(k − 1)` and `b = ways(k)`; the next value is `a + b`.

**Common wrong turn here:** updating `a` before using it to compute the new `b`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `a, b = 1, 1` (ways(0), ways(1)).
2. Repeat n − 1 times: `a, b = b, a + b`.
3. Return `b`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 1` | `1` | smallest input |
| `n = 2` | `2` | base cases |
| `n = 3` | `3` | first real step |
| `n = 5` | `8` | the ordinary case |
| `n = 30` | `1346269` | plain recursion already makes 2.7·10^6 calls |

**Common wrong turn here:** testing only small n, where plain recursion looks fine; at n = 45 it needs about 3.7·10^9 calls (about 110 s measured on CPython 3.14 here).

## If you got stuck
- **At step 3:** a comprehension gap. List the sequences for n = 4 by their last move.
- **At step 5:** the real algorithmic difficulty here is small: every way to reach k ends with a 1-step or a 2-step.
- **At step 7:** an implementation problem. Use simultaneous assignment.
