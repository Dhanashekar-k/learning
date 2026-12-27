# Print all primes till N: model 7-step loop

[Print all primes till N (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/print-all-primes-till-n?category=sieve-of-eratosthenes&source=strivers-a2z-dsa-sheet) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `primeTillN(self, n)` returning the primes ≤ n in order [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^6 [Unclear].
- Sieve, O(n log log n) [Certain].

**Common wrong turn here:** trial-dividing each number.

## 2. Contract
- **Input:** n.
- **Output:** the sorted list of primes ≤ n [Certain].
- **Edge cases the output must handle:**
  - n = 1 ([]);
  - n = 2;
  - n prime.

**Common wrong turn here:** excluding n when it is prime.

## 3. Brute force
Trial-divide every number up to n. Time O(n √n), space O(π(n)) [Certain].

**Common wrong turn here:** starting at 1.

## 4. Target complexity
O(n log log n) [Certain].

**Common wrong turn here:** O(n) with a linear sieve (same in practice).

## 5. Redundancy
> Trial division tests each number independently, though crossing out multiples of each prime from p² marks all composites in near-linear total work.

**Common wrong turn here:** not naming the sieve.

## 6. Tool and invariant
> After processing all p ≤ √n, the unmarked numbers in [2, n] are exactly the primes.

**Common wrong turn here:** sieving only up to √n and then listing only up to √n.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sieve to n.
2. Collect unmarked indices ≥ 2.
3. Return them.

| Input | Expected | What it catches |
|---|---|---|
| `n = 10` | `[2, 3, 5, 7]` | the ordinary case |
| `n = 1` | `[]` | none |
| `n = 2` | `[2]` | smallest |
| `n = 20` | `[2, 3, 5, 7, 11, 13, 17, 19]` | more |

**Common wrong turn here:** no n = 1 test.

## If you got stuck
- **At step 3:** a comprehension gap. Sieve to 20 by hand.
- **At step 5:** the real algorithmic difficulty. Where can a prime p start crossing out?
- **At step 7:** an implementation problem. Include n if prime.
