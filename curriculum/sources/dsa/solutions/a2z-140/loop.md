# Divide two numbers without multiplication and division: model 7-step loop

[Divide Two Integers (LeetCode 29, Striver A2Z item)](https://leetcode.com/problems/divide-two-integers/) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 32-bit signed inputs, divisor ≠ 0; the result is truncated toward zero and clamped to 2^31 − 1 [Likely].
- Shift-and-subtract is O(32) steps [Certain].

**Common wrong turn here:** repeated subtraction (2^31 steps for large quotients).

## 2. Contract
- **Input:** dividend, divisor.
- **Output:** the truncated quotient, with −2^31 / −1 clamped to 2^31 − 1 [Certain].
- **Edge cases the output must handle:**
  - −2^31 / −1 (overflow);
  - negative results (truncate toward zero);
  - dividend 0.

**Common wrong turn here:** flooring negative quotients (Python's // does that).

## 3. Brute force
Subtract |divisor| from |dividend| until it no longer fits, counting steps. Time O(|quotient|), space O(1) [Certain].

**Common wrong turn here:** handling signs inside the loop.

## 4. Target complexity
O(log |quotient|) [Certain].

**Common wrong turn here:** nothing faster in this model.

## 5. Redundancy
> Subtracting one divisor at a time repeats work that subtracting divisor · 2^k at once does, and the quotient's binary digits are exactly which shifted divisors fit.

**Common wrong turn here:** not naming the binary digits of the quotient.

## 6. Tool and invariant
> Scanning shifts from 31 down, a holds the remainder so far; divisor << s fits into a at most once per s, and q gains 2^s when it does.

**Common wrong turn here:** scanning shifts upward (takes too much early).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Clamp the overflow case; record the sign; work with absolute values.
2. For s from 31 down to 0: if (a >> s) ≥ b, subtract b << s and add 1 << s.
3. Apply the sign.

| Input | Expected | What it catches |
|---|---|---|
| `dividend = 10, divisor = 3` | `3` | the ordinary case |
| `dividend = 7, divisor = -3` | `-2` | truncate toward zero |
| `dividend = -2147483648, divisor = -1` | `2147483647` | overflow clamp |
| `dividend = 0, divisor = 5` | `0` | zero |
| `dividend = 1, divisor = 1` | `1` | one |

**Common wrong turn here:** no overflow test.

## If you got stuck
- **At step 3:** a comprehension gap. Divide 10 by 3 using 3, 6, 12.
- **At step 5:** the real algorithmic difficulty. What do the shifted divisors that fit spell?
- **At step 7:** an implementation problem. Clamp before anything else.
