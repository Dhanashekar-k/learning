# Find Nth root of a number: model 7-step loop

[Find Nth root of a number (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/find-nth-root-of-m5843/1) · Day 11, optional · Tools allowed: Days 1 to 11 (binary search on the answer, Day 11)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return the integer x with x^n == m, or −1 if no integer root exists; signature `nthRoot(self, n, m)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 30; 1 ≤ m ≤ 10^9 [Unclear].
- Binary search over x in [1, m] takes about 30 steps, each a power of at most n multiplications [Certain].

**Common wrong turn here:** m ** (1 / n) with rounding, which misjudges large exact powers.

## 2. Contract
- **Input:** n, m.
- **Output:** x with x^n = m, or −1 [Certain].
- **Edge cases the output must handle:**
  - n = 1 (x = m);
  - m = 1 (x = 1);
  - m not a perfect power (−1).

**Common wrong turn here:** returning ⌊m^(1/n)⌋ when no exact root exists.

## 3. Brute force
Try x = 1, 2, … while x^n ≤ m. Time O(m^(1/n) · n), space O(1) [Certain].

**Common wrong turn here:** stopping at x^n ≥ m without checking equality.

## 4. Target complexity
O(n log m) [Certain].

**Common wrong turn here:** nothing faster is needed.

## 5. Redundancy
> Trying every x repeats the power test, though x^n is increasing in x, so binary search finds the only candidate.

**Common wrong turn here:** not naming the monotone function.

## 6. Tool and invariant
> Search x in [1, m]: x^n < m → lo = mid + 1; x^n > m → hi = mid − 1; equal → return mid; capping the power at m + 1 avoids huge numbers.

**Common wrong turn here:** computing mid ** n for mid up to 10^9 and n = 30 (fine in Python, slow; capping keeps it small).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo, hi = 1, m.
2. Compare a capped power with m.
3. Return mid on equality, −1 at the end.

| Input | Expected | What it catches |
|---|---|---|
| `n = 3, m = 27` | `3` | the ordinary case |
| `n = 4, m = 69` | `-1` | no root |
| `n = 1, m = 14` | `14` | n = 1 |
| `n = 5, m = 1` | `1` | m = 1 |

**Common wrong turn here:** no 'no root' test.

## If you got stuck
- **At step 3:** a comprehension gap. Does 69 have an integer fourth root?
- **At step 5:** the real algorithmic difficulty. Why is the power monotone in x?
- **At step 7:** an implementation problem. Cap the power to stop early.
