# 50. Pow(x, n): model 7-step loop

[LeetCode 50](https://leetcode.com/problems/powx-n/) · Day 15, core · Tools allowed: Days 1 to 15 (recursion, Day 15).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- `−100 < x < 100`; n is any 32-bit integer, from −2^31 to 2^31 − 1; x ≠ 0 when n < 0; the result fits comfortably in a double [Likely].
- |n| up to 2^31 means a loop of |n| multiplications (about 2·10^9) is far too slow; O(log |n|) is required [Certain].

**Common wrong turn here:** negating n = −2^31 in a fixed-width language, which overflows (Python integers do not).

## 2. Contract
- **Input:** a float `x` and an integer `n`.
- **Output:** x^n as a float; answers within normal floating-point error are accepted [Likely].
- **Edge cases the output must handle:**
  - n = 0 (answer 1, even for x = 0 here [Likely]);
  - negative n;
  - n = −2^31;
  - x = 1 or −1 with huge n;
  - negative x with odd and even n.

**Common wrong turn here:** losing the sign for negative x with odd n.

## 3. Brute force
Multiply x by itself |n| times, take the reciprocal if n < 0. Time O(|n|), space O(1) [Certain].

**Common wrong turn here:** computing `1 / x` repeatedly, which compounds rounding error and still takes |n| steps.

## 4. Target complexity
O(log |n|) [Certain].

**Common wrong turn here:** calling the library power function, which sidesteps what is being tested.

## 5. Redundancy
> The loop multiplies by x one factor at a time, though x^n is (x^(n/2))^2 (times x when n is odd), so one squaring replaces half of the remaining multiplications.

**Common wrong turn here:** "too many multiplications" without the halving identity.

## 6. Tool and invariant
> Binary exponentiation: keep `result · base^e = x^|n|`; when e is odd multiply result by base, then square base and halve e, until e = 0; for negative n return the reciprocal.

**Common wrong turn here:** recursing twice on n/2 (`pow(x, n/2) * pow(x, n/2)`), which brings back O(n) time.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `e = abs(n)`, `base = x`, `result = 1.0`.
2. While e: if e is odd, `result *= base`; `base *= base`; `e //= 2`.
3. Return `result` if n ≥ 0 else `1 / result`.

| Input | Expected | What it catches |
|---|---|---|
| `x = 2.0, n = 10` | `1024.0` | the ordinary case |
| `x = 2.0, n = -2` | `0.25` | negative exponent |
| `x = -2.0, n = 3` | `-8.0` | negative base, odd exponent |
| `x = 5.0, n = 0` | `1.0` | zero exponent |
| `x = 0.5, n = -3` | `8.0` | base below 1 with a negative exponent |
| `x = 0.0, n = 5` | `0.0` | zero base |

**Common wrong turn here:** never testing n = −2^31 (done in the checker's timed inputs; too slow for the brute force).

## If you got stuck
- **At step 3:** a comprehension gap. Compute 2^10 by hand with as few multiplications as you can.
- **At step 5:** the real algorithmic difficulty. Write n in binary; each bit says whether a squared power is in the product.
- **At step 7:** an implementation problem. One recursive call (or the loop above), and handle the sign of n once.
