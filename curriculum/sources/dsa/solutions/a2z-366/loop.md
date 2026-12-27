# Check if the Number is Armstrong: model 7-step loop

[Armstrong Number (LeetCode 1134, Striver A2Z item)](https://leetcode.com/problems/armstrong-number/) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^8 [Likely].
- At most 9 digits, so any method is O(digits) [Certain].

**Common wrong turn here:** raising digits to the power 3 always (the power is the digit count).

## 2. Contract
- **Input:** n.
- **Output:** `True` if the sum of each digit raised to the number of digits equals n [Certain].
- **Edge cases the output must handle:**
  - one digit (always True);
  - 153;
  - a near miss.

**Common wrong turn here:** using the digit count of the sum instead of n.

## 3. Brute force
Convert to a string and sum int(d) ** len(s). Time O(k) for k digits, space O(k) [Certain].

**Common wrong turn here:** using a fixed exponent.

## 4. Target complexity
O(k) [Certain].

**Common wrong turn here:** nothing faster: every digit is read.

## 5. Redundancy
> Nothing is redundant here; the arithmetic version only avoids building a string by peeling digits with divmod after counting them.

**Common wrong turn here:** claiming a big speed-up.

## 6. Tool and invariant
> After counting k digits, repeatedly x, d = divmod(x, 10) adds d^k for each digit exactly once.

**Common wrong turn here:** counting digits of 0 as 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. k = number of digits.
2. Sum d^k over digits by divmod.
3. Compare with n.

| Input | Expected | What it catches |
|---|---|---|
| `n = 153` | `True` | the classic |
| `n = 123` | `False` | not Armstrong |
| `n = 1` | `True` | one digit |
| `n = 9474` | `True` | four digits |

**Common wrong turn here:** no four-digit test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute 1³ + 5³ + 3³.
- **At step 5:** the real algorithmic difficulty. Which exponent applies to 9474?
- **At step 7:** an implementation problem. Count digits first.
