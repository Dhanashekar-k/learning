# 204. Count Primes: model 7-step loop

[LeetCode 204](https://leetcode.com/problems/count-primes/) · Day 36 · Tools allowed: Days 1 to 36 (sieve of Eratosthenes, Day 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ n ≤ 5·10^6 [Likely].
- Trial division for every number is O(n √n) ≈ 10^10: too slow. The sieve is O(n log log n) [Certain].

**Common wrong turn here:** counting primes ≤ n instead of < n.

## 2. Contract
- **Input:** n.
- **Output:** the number of primes strictly less than n [Certain].
- **Edge cases the output must handle:**
  - n = 0, 1, 2 (0);
  - n = 3 (1);
  - n itself prime (not counted).

**Common wrong turn here:** treating 1 as prime.

## 3. Brute force
For each k < n, trial-divide by 2..√k. Time O(n √n), space O(1) [Certain].

**Common wrong turn here:** dividing all the way to k − 1.

## 4. Target complexity
O(n log log n) time, O(n) space [Certain].

**Common wrong turn here:** a list of Python bools crossed off one element at a time, which is slow at 5·10^6.

## 5. Redundancy
> Trial division tests every number against many divisors independently, though each prime p can cross off all its multiples in one sweep starting at p^2, so composite status is decided by the primes up to √n.

**Common wrong turn here:** starting the crossing-off at 2p instead of p^2 (correct, just slower).

## 6. Tool and invariant
> When the sieve reaches p with p still marked, p is prime (no smaller prime divides it); crossing off p^2, p^2 + p, … marks every composite whose smallest prime factor is p.

**Common wrong turn here:** looping p up to n instead of √n.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If n < 3, return 0; `is_p = bytearray([1]) · n`, mark 0 and 1.
2. For p in 2..√n: if marked, clear `is_p[p·p :: p]` with a slice assignment.
3. Return `sum(is_p)`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 10` | `4` | the ordinary case |
| `n = 0` | `0` | zero |
| `n = 2` | `0` | strictly less than |
| `n = 3` | `1` | first prime |
| `n = 100` | `25` | larger n |

**Common wrong turn here:** no test where n is itself prime.

## If you got stuck
- **At step 3:** a comprehension gap. List the primes below 10.
- **At step 5:** the real algorithmic difficulty here is small: let primes cross off their multiples.
- **At step 7:** an implementation problem. Slice assignment with the right length: `len(range(p*p, n, p))`.
