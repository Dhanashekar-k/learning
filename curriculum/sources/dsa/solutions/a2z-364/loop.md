# Check for Perfect Number: model 7-step loop

[Perfect Numbers (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/perfect-numbers3207/1) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `isPerfectNumber(self, n)`; a perfect number equals the sum of its proper divisors [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^12 [Unclear].
- Divisor pairs up to √n: 10^6 steps [Certain].

**Common wrong turn here:** treating 1 as perfect (its proper divisors sum to 0).

## 2. Contract
- **Input:** n.
- **Output:** `True` if the proper divisors of n sum to n [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - a perfect square (its root counted once);
  - 6 and 28.

**Common wrong turn here:** including n itself in the sum.

## 3. Brute force
Sum every d < n that divides n. Time O(n), space O(1) [Certain].

**Common wrong turn here:** looping to n inclusive.

## 4. Target complexity
O(√n) [Certain].

**Common wrong turn here:** O(n^(1/3)) or better with factorisation tricks (not needed).

## 5. Redundancy
> Divisors come in pairs (d, n / d) with d ≤ √n, so scanning past √n only revisits partners already counted.

**Common wrong turn here:** not naming divisor pairs.

## 6. Tool and invariant
> For each d ≤ √n dividing n, add d and n / d (once if equal); subtract n at the end because n itself was added as the partner of 1.

**Common wrong turn here:** adding the square root twice.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If n = 1 return False.
2. Sum pairs up to √n.
3. Compare total − n with n.

| Input | Expected | What it catches |
|---|---|---|
| `n = 6` | `True` | smallest perfect |
| `n = 28` | `True` | second perfect |
| `n = 10` | `False` | not perfect |
| `n = 1` | `False` | one |

**Common wrong turn here:** no n = 1 test.

## If you got stuck
- **At step 3:** a comprehension gap. List the divisors of 28 in pairs.
- **At step 5:** the real algorithmic difficulty. Why stop at √n?
- **At step 7:** an implementation problem. Do not double-count the square root.
