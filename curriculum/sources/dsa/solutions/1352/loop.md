# 1352. Product of the Last K Numbers: model 7-step loop

[LeetCode 1352](https://leetcode.com/problems/product-of-the-last-k-numbers/) · Day 20, mock interview · Best tool: prefix products that restart at zero (prefix sums from Day 6, adapted).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 4·10^4 calls in total; each added number is 0 to 100; k is at most the count so far; the product of any contiguous run fits in a 32-bit integer [Likely].
- Multiplying the last k numbers per query is O(k), up to about 4·10^4 per call and 10^9 overall: too slow. O(1) per call is the target [Certain].

**Common wrong turn here:** prefix products with division and no plan for zeros, which divides by zero.

## 2. Contract
- **Input:** calls `add(num)` and `getProduct(k)` on `ProductOfNumbers`.
- **Output:** `getProduct(k)` returns the product of the last k added numbers [Certain].
- **Edge cases the output must handle:**
  - a zero inside the last k (answer 0);
  - a zero just before the last k (does not count);
  - k equal to the number of values added since the last zero.

**Common wrong turn here:** returning 0 whenever any zero has ever been added.

## 3. Brute force
Store every number; multiply the last k on each query. Time O(k) per query, space O(n) [Certain].

**Common wrong turn here:** iterating from the start of the list instead of the end.

## 4. Target complexity
O(1) per call [Certain].

**Common wrong turn here:** a segment tree (O(log n)), unnecessary here.

## 5. Redundancy
> Each query re-multiplies numbers that earlier queries already multiplied, though a running prefix product turns any suffix product into one division, provided no zero lies inside it.

**Common wrong turn here:** "multiplication repeats" without handling zeros.

## 6. Tool and invariant
> Keep `pre`, the prefix products since the last zero, starting `[1]`; `add(0)` resets `pre` to `[1]`, `add(x)` appends `pre[-1]·x`; `getProduct(k)` is 0 if `k ≥ len(pre)` (the run reaches back to a zero), else `pre[-1] // pre[-1 − k]`.

**Common wrong turn here:** using `k > len(pre)` instead of `≥`, which misses a zero exactly k back.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Constructor: `pre = [1]`.
2. `add`: reset on zero, else append the running product.
3. `getProduct`: compare k with `len(pre)`, then divide.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["ProductOfNumbers", "add", "getProduct"], args = [[], [7], [1]]` | `[None, None, 7]` | one number |
| `ops = ["ProductOfNumbers", "add", "add", "add", "getProduct", "getProduct"], args = [[], [0], [5], [6], [2], [3]]` | `[None, None, None, None, 30, 0]` | a zero just outside, then inside |
| `ops = ["ProductOfNumbers", "add", "add", "getProduct", "add", "getProduct", "getProduct"], args = [[], [2], [3], [2], [1], [3], [1]]` | `[None, None, None, 6, None, 6, 1]` | ones and the full range |
| `ops = ["ProductOfNumbers", "add", "add", "getProduct"], args = [[], [100], [100], [2]]` | `[None, None, None, 10000]` | large factors |
| `ops = ["ProductOfNumbers", "add", "add", "add", "getProduct", "getProduct"], args = [[], [3], [0], [4], [1], [2]]` | `[None, None, None, None, 4, 0]` | a zero between numbers |

**Common wrong turn here:** no test where the zero is exactly k positions back.

## If you got stuck
- **At step 3:** a comprehension gap. Track the list and answer the second test's queries by hand.
- **At step 5:** the real algorithmic difficulty. Suffix product = prefix quotient, and a zero splits the history.
- **At step 7:** an implementation problem. Reset on zero, and return 0 when k reaches back past the reset.
