# XOR of numbers in a given range: model 7-step loop

[Find XOR of numbers from L to R (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/find-xor-of-numbers-from-l-to-r/1) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `findXOR(self, l, r)` with 1 ≤ l ≤ r [Unclear].

## 1. Constraints
- 1 ≤ l ≤ r ≤ 10^9 [Unclear].
- Prefix XOR in O(1) via the period-4 pattern [Certain].

**Common wrong turn here:** looping over the range (10^9 steps).

## 2. Contract
- **Input:** l, r.
- **Output:** l ^ (l + 1) ^ … ^ r [Certain].
- **Edge cases the output must handle:**
  - l = r;
  - l = 1;
  - ranges starting at a multiple of 4.

**Common wrong turn here:** using f(r) ^ f(l) instead of f(r) ^ f(l − 1).

## 3. Brute force
XOR every number in [l, r]. Time O(r − l), space O(1) [Certain].

**Common wrong turn here:** excluding r.

## 4. Target complexity
O(1) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> The loop XORs numbers one by one, though f(n) = 0 ^ 1 ^ … ^ n follows a period-4 pattern (n, 1, n + 1, 0 for n mod 4 = 0, 1, 2, 3), and the range is f(r) ^ f(l − 1).

**Common wrong turn here:** not naming the prefix XOR.

## 6. Tool and invariant
> XOR is its own inverse, so f(r) ^ f(l − 1) cancels 0..l − 1 and leaves l..r.

**Common wrong turn here:** the n mod 4 table order.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. f(n) by n mod 4.
2. Return f(r) ^ f(l − 1).
3. f(0) = 0.

| Input | Expected | What it catches |
|---|---|---|
| `l = 4, r = 8` | `8` | the ordinary case |
| `l = 3, r = 7` | `3` | odd start |
| `l = 1, r = 1` | `1` | single value |
| `l = 2, r = 3` | `1` | pair |

**Common wrong turn here:** no single-value test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute f(0)..f(8).
- **At step 5:** the real algorithmic difficulty. How do two prefixes combine?
- **At step 7:** an implementation problem. Use l − 1.
