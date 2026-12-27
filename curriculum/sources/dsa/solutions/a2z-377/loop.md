# Check if a Number is Prime or Not: model 7-step loop

[Check if a Number is Prime or Not (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/check-if-a-number-is-prime-or-not?category=basic-recursion&source=strivers-a2z-dsa-sheet) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `checkPrime(self, n)` [Unclear]. The sheet files this under recursion; the arithmetic is the same as the GeeksforGeeks prime check, so this file shows the 6k ± 1 refinement.

## 1. Constraints
- 1 ≤ n ≤ 10^12 here [Unclear].
- O(√n) trial division; 6k ± 1 cuts the candidates to a third [Certain].

**Common wrong turn here:** testing even divisors after 2.

## 2. Contract
- **Input:** n.
- **Output:** `True` if n is prime [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - n = 2 or 3;
  - n = 25 and 49 (squares of 6k ± 1 primes).

**Common wrong turn here:** calling 1 prime.

## 3. Brute force
Test every d in 2..n − 1. Time O(n), space O(1) [Certain].

**Common wrong turn here:** including n.

## 4. Target complexity
O(√n) [Certain].

**Common wrong turn here:** O(log³ n) with Miller-Rabin (see the GeeksforGeeks prime check).

## 5. Redundancy
> Plain trial division tests multiples of 2 and 3, though every prime above 3 is 6k ± 1, so after checking 2 and 3 only those candidates up to √n matter.

**Common wrong turn here:** not naming the 6k ± 1 form.

## 6. Tool and invariant
> Numbers 6k, 6k ± 2 and 6k + 3 are divisible by 2 or 3; so testing 2, 3 and then d = 5, 7, 11, 13, … (step 6) up to √n covers every possible smallest prime factor.

**Common wrong turn here:** testing only 6k − 1.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. n < 2 → False; n < 4 → True; divisible by 2 or 3 → False.
2. For d = 5, 11, 17, … while d² ≤ n: test d and d + 2.
3. Return True.

| Input | Expected | What it catches |
|---|---|---|
| `n = 5` | `True` | prime |
| `n = 1` | `False` | one |
| `n = 3` | `True` | small prime |
| `n = 49` | `False` | square of 7 |

**Common wrong turn here:** no square test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the numbers 24..36 by their remainder mod 6.
- **At step 5:** the real algorithmic difficulty. Which residues can a prime above 3 have?
- **At step 7:** an implementation problem. Test d and d + 2 together.
