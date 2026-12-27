# Check for Prime Number: model 7-step loop

[Prime Number (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/prime-number2314/1) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36); Miller-Rabin in Approach 2 is not in the plan

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `isPrime(self, n)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^12 here [Unclear].
- Trial division to √n is 10^6 steps [Certain].

**Common wrong turn here:** treating 1 as prime.

## 2. Contract
- **Input:** n.
- **Output:** `True` if n is prime [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - n = 2;
  - a square of a prime.

**Common wrong turn here:** testing divisors only up to n / 2 (correct but slow).

## 3. Brute force
Test every d in 2..n − 1. Time O(n), space O(1) [Certain].

**Common wrong turn here:** including n itself.

## 4. Target complexity
O(√n) [Certain].

**Common wrong turn here:** O(log³ n) with deterministic Miller-Rabin (Approach 2).

## 5. Redundancy
> Any composite n has a divisor ≤ √n, so divisors above √n never need testing.

**Common wrong turn here:** not naming the √n bound.

## 6. Tool and invariant
> If no d in 2..⌊√n⌋ divides n (and n ≥ 2), n is prime.

**Common wrong turn here:** the loop bound d * d < n (misses perfect squares).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. n < 2 → False.
2. Try d from 2 while d * d ≤ n.
3. Return True if none divides.

| Input | Expected | What it catches |
|---|---|---|
| `n = 7` | `True` | prime |
| `n = 1` | `False` | one |
| `n = 2` | `True` | smallest prime |
| `n = 25` | `False` | square of a prime |

**Common wrong turn here:** no square test.

## If you got stuck
- **At step 3:** a comprehension gap. Why is 25 a trap for d * d < n?
- **At step 5:** the real algorithmic difficulty. Where must a divisor of a composite lie?
- **At step 7:** an implementation problem. Use d * d ≤ n.
