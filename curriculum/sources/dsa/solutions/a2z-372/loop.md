# GCD of Two Numbers: model 7-step loop

[GCD of two numbers (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/gcd-of-two-numbers3459/1) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `gcd(self, a, b)` for positive integers [Unclear].

## 1. Constraints
- 1 ≤ a, b ≤ 10^9 [Unclear].
- Euclid is O(log min(a, b)) [Certain].

**Common wrong turn here:** checking every number from min(a, b) down (10^9 steps).

## 2. Contract
- **Input:** a, b.
- **Output:** gcd(a, b) [Certain].
- **Edge cases the output must handle:**
  - a = b;
  - coprime;
  - one divides the other.

**Common wrong turn here:** returning the lcm.

## 3. Brute force
Try d from min(a, b) down to 1 and return the first common divisor. Time O(min(a, b)), space O(1) [Certain].

**Common wrong turn here:** trying from 1 upward and returning the first hit (that is always 1).

## 4. Target complexity
O(log min(a, b)) [Certain].

**Common wrong turn here:** nothing much faster.

## 5. Redundancy
> The downward scan tests numbers that cannot be gcds, though gcd(a, b) = gcd(b, a mod b), which shrinks the pair geometrically.

**Common wrong turn here:** not naming the remainder identity.

## 6. Tool and invariant
> Common divisors of (a, b) and (b, a mod b) are the same, so the gcd is preserved until b = 0, when it is a.

**Common wrong turn here:** looping while a instead of while b.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. While b: a, b = b, a % b.
2. Return a.
3. (Recursion works too.)

| Input | Expected | What it catches |
|---|---|---|
| `a = 20, b = 28` | `4` | the ordinary case |
| `a = 60, b = 36` | `12` | larger first |
| `a = 1, b = 1` | `1` | equal |
| `a = 7, b = 13` | `1` | coprime |

**Common wrong turn here:** no coprime test.

## If you got stuck
- **At step 3:** a comprehension gap. Run Euclid on 60 and 36.
- **At step 5:** the real algorithmic difficulty. Which divisors do (a, b) and (b, a mod b) share?
- **At step 7:** an implementation problem. Stop when b is 0.
