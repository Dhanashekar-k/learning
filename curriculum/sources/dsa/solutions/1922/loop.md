# 1922. Count Good Numbers: model 7-step loop

[LeetCode 1922](https://leetcode.com/problems/count-good-numbers/) · Day 36 · Tools allowed: Days 1 to 36 (fast exponentiation, Day 15; modular arithmetic, Day 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^15; answer modulo 10^9 + 7 [Likely].
- Even a loop of length n is impossible; fast exponentiation is O(log n) [Certain].

**Common wrong turn here:** a loop multiplying by 5 and 4 alternately.

## 2. Contract
- **Input:** n, the length of a digit string (leading zeros allowed).
- **Output:** the number of strings whose digits at even indices are even (0, 2, 4, 6, 8) and at odd indices are prime (2, 3, 5, 7), modulo 10^9 + 7 [Certain].
- **Edge cases the output must handle:**
  - n = 1 (5);
  - odd n (one more even index than odd indices);
  - very large n.

**Common wrong turn here:** swapping the counts (even indices have 5 choices, odd indices 4).

## 3. Brute force
Enumerate all 10^n digit strings and check each position. Time O(10^n · n), space O(n) [Certain].

**Common wrong turn here:** 1-based indexing, which swaps the roles of the positions.

## 4. Target complexity
O(log n) [Certain].

**Common wrong turn here:** computing 5^k exactly before reducing.

## 5. Redundancy
> Positions are independent, so the count is a product: 5 choices for each of the ⌈n/2⌉ even indices and 4 for each of the ⌊n/2⌋ odd indices, which fast modular exponentiation evaluates.

**Common wrong turn here:** "too many strings" without the product rule.

## 6. Tool and invariant
> Answer = 5^⌈n/2⌉ · 4^⌊n/2⌋ mod 10^9 + 7, with each power computed by square-and-multiply (invariant: result · base^e equals the target power at every step).

**Common wrong turn here:** forgetting to reduce after each multiplication in a hand-written power loop.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `even = (n + 1) // 2`, `odd = n // 2`.
2. Compute both powers mod M.
3. Return their product mod M.

| Input | Expected | What it catches |
|---|---|---|
| `n = 1` | `5` | one digit |
| `n = 2` | `20` | one of each |
| `n = 3` | `100` | odd length |
| `n = 4` | `400` | the ordinary case |
| `n = 5` | `2000` | odd length again |

**Common wrong turn here:** only even n in the tests.

## If you got stuck
- **At step 3:** a comprehension gap. List the choices for each position of a length-4 string.
- **At step 5:** the real algorithmic difficulty here is small: independent positions multiply.
- **At step 7:** an implementation problem. Use `pow(base, exp, M)` or reduce at every step.
