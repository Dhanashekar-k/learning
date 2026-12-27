# 779. K-th Symbol in Grammar: model 7-step loop

[LeetCode 779](https://leetcode.com/problems/k-th-symbol-in-grammar/) · Day 15, core · Tools allowed: Days 1 to 15 (recursion, Day 15).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- `1 ≤ n ≤ 30`; `1 ≤ k ≤ 2^(n − 1)` [Likely].
- Row n has 2^(n − 1) symbols, about 5·10^8 for n = 30: building it is out of the question; O(n) or O(log k) is needed [Certain].

**Common wrong turn here:** generating rows as strings, which works to about n = 20 and then runs out of memory.

## 2. Contract
- **Input:** n and k (1-indexed).
- **Output:** the k-th symbol (0 or 1) of row n, where row 1 is `0` and each row replaces 0 with `01` and 1 with `10` [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - k = 1 (always 0);
  - k at the end of the row.

**Common wrong turn here:** mixing 0-indexed and 1-indexed positions when moving to the parent.

## 3. Brute force
Build each row from the previous one up to row n and index it. Time and space O(2^n) [Certain].

**Common wrong turn here:** building row n from scratch for every query position.

## 4. Target complexity
O(n) (or O(1) with a bit count) [Certain].

**Common wrong turn here:** memoising whole rows, which keeps the exponential size.

## 5. Redundancy
> The brute force builds 2^(n − 1) symbols to read one, though position k in row n comes from position ⌈k/2⌉ in row n − 1, copied when k is odd and flipped when k is even.

**Common wrong turn here:** "the row is long" without the parent relation.

## 6. Tool and invariant
> Recurse on the parent: `symbol(n, k) = symbol(n − 1, ⌈k/2⌉)` if k is odd, else its flip, with `symbol(1, 1) = 0`; unrolled, the answer is the parity of the number of 1 bits in k − 1.

**Common wrong turn here:** flipping on odd k instead of even k.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If n = 1, return 0.
2. `p = kthGrammar(n − 1, (k + 1) // 2)`.
3. Return `p` if k is odd, else `1 − p`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 1, k = 1` | `0` | the base case |
| `n = 2, k = 1` | `0` | left child copies |
| `n = 2, k = 2` | `1` | right child flips |
| `n = 4, k = 5` | `1` | a few levels |
| `n = 5, k = 16` | `0` | the last position |
| `n = 3, k = 3` | `1` | middle of a row |

**Common wrong turn here:** never testing the last position of a row.

## If you got stuck
- **At step 3:** a comprehension gap. Write rows 1 to 4 and draw where each symbol came from.
- **At step 5:** the real algorithmic difficulty. Every symbol has a parent one row up; find the formula for the parent's position.
- **At step 7:** an implementation problem. Parent is `(k + 1) // 2`; flip on even k.
