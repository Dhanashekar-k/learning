# Divisors of a Number: model 7-step loop

[All divisors of a Number (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/all-divisors-of-a-number/1) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `divisors(self, n)` returning all divisors in ascending order [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^9 [Unclear].
- Pairs up to √n: about 3 · 10^4 steps [Certain].

**Common wrong turn here:** scanning to n.

## 2. Contract
- **Input:** n.
- **Output:** the sorted list of divisors of n [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - a prime;
  - a perfect square.

**Common wrong turn here:** listing the square root twice.

## 3. Brute force
Test every d from 1 to n. Time O(n), space O(number of divisors) [Certain].

**Common wrong turn here:** stopping at n / 2 and forgetting n.

## 4. Target complexity
O(√n) [Certain].

**Common wrong turn here:** faster only with a factorisation.

## 5. Redundancy
> Divisors above √n are the partners n / d of divisors below √n, so scanning to √n finds all of them.

**Common wrong turn here:** not naming divisor pairs.

## 6. Tool and invariant
> small collects d ≤ √n in ascending order; large collects n / d in descending order; small + reversed(large) is sorted, with the root once.

**Common wrong turn here:** appending partners to the same list and forgetting to sort.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. small, large = [], [].
2. For d up to √n dividing n: small.append(d); if d ≠ n / d, large.append(n / d).
3. Return small + large reversed.

| Input | Expected | What it catches |
|---|---|---|
| `n = 20` | `[1, 2, 4, 5, 10, 20]` | the ordinary case |
| `n = 1` | `[1]` | one |
| `n = 7` | `[1, 7]` | prime |
| `n = 36` | `[1, 2, 3, 4, 6, 9, 12, 18, 36]` | perfect square |

**Common wrong turn here:** no perfect-square test.

## If you got stuck
- **At step 3:** a comprehension gap. Pair the divisors of 36.
- **At step 5:** the real algorithmic difficulty. Where does each pair's smaller member lie?
- **At step 7:** an implementation problem. Add the root once.
