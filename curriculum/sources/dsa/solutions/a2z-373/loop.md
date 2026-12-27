# LCM of two numbers: model 7-step loop

[LCM of two numbers (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/lcm-of-two-numbers/1) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `lcm(self, a, b)` for positive integers [Unclear].

## 1. Constraints
- 1 ≤ a, b ≤ 10^9 [Unclear].
- lcm = a / gcd · b, O(log) [Certain].

**Common wrong turn here:** computing a · b / gcd in a fixed-width language (overflow; divide first).

## 2. Contract
- **Input:** a, b.
- **Output:** lcm(a, b) [Certain].
- **Edge cases the output must handle:**
  - a = b;
  - coprime (a · b);
  - one divides the other.

**Common wrong turn here:** returning a · b always.

## 3. Brute force
Step through multiples of max(a, b) until one is divisible by the other number. Time O(min(a, b)), space O(1) [Certain].

**Common wrong turn here:** stepping by 1.

## 4. Target complexity
O(log min(a, b)) [Certain].

**Common wrong turn here:** nothing much faster.

## 5. Redundancy
> Stepping through multiples ignores that a · b = gcd · lcm, so one Euclid run gives the lcm.

**Common wrong turn here:** not naming gcd · lcm = a · b.

## 6. Tool and invariant
> lcm(a, b) = a // gcd(a, b) · b, with the division exact.

**Common wrong turn here:** dividing after multiplying (fine in Python, overflows elsewhere).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. g = gcd(a, b).
2. Return a // g · b.
3. (Mention overflow in other languages.)

| Input | Expected | What it catches |
|---|---|---|
| `a = 5, b = 10` | `10` | one divides the other |
| `a = 14, b = 8` | `56` | shared factor |
| `a = 1, b = 1` | `1` | ones |
| `a = 7, b = 13` | `91` | coprime |

**Common wrong turn here:** no coprime test.

## If you got stuck
- **At step 3:** a comprehension gap. Factor 14 and 8.
- **At step 5:** the real algorithmic difficulty. How do gcd and lcm relate?
- **At step 7:** an implementation problem. Divide before multiplying.
