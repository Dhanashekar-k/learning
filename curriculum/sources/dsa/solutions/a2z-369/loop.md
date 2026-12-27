# Count of Prime Numbers till N: model 7-step loop

[Count of Prime Numbers till N (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/count-of-prime-numbers-till-n?category=basic-maths&source=strivers-a2z-dsa-sheet) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: count the primes ≤ n (LeetCode 204 counts primes < n); signature `countPrimes(self, n)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^6 [Unclear].
- Sieve of Eratosthenes, O(n log log n) [Certain].

**Common wrong turn here:** trial-dividing every number.

## 2. Contract
- **Input:** n.
- **Output:** the number of primes in [2, n] [Certain].
- **Edge cases the output must handle:**
  - n = 1 (0);
  - n = 2 (1);
  - n prime itself (counted).

**Common wrong turn here:** counting primes < n.

## 3. Brute force
Trial-divide every number up to n. Time O(n √n), space O(1) [Certain].

**Common wrong turn here:** starting at 1.

## 4. Target complexity
O(n log log n) [Certain].

**Common wrong turn here:** O(n) with a linear sieve (same in practice).

## 5. Redundancy
> Trial division retests each number against many divisors independently, though crossing out multiples of each prime marks every composite once per prime factor.

**Common wrong turn here:** not naming crossing out multiples.

## 6. Tool and invariant
> When p is reached unmarked it is prime; crossing out from p² suffices because smaller multiples have a smaller prime factor already processed.

**Common wrong turn here:** starting the crossing at 2p (correct, slower) or at p (marks p itself).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. is_p = [True] · (n + 1); mark 0 and 1.
2. For p while p² ≤ n: if prime, mark p², p² + p, … .
3. Count the Trues.

| Input | Expected | What it catches |
|---|---|---|
| `n = 10` | `4` | the ordinary case |
| `n = 1` | `0` | nothing |
| `n = 2` | `1` | smallest |
| `n = 30` | `10` | n not prime |

**Common wrong turn here:** no n = 2 test.

## If you got stuck
- **At step 3:** a comprehension gap. Sieve up to 30 by hand.
- **At step 5:** the real algorithmic difficulty. Which composites does a prime p need to mark?
- **At step 7:** an implementation problem. Start at p².
