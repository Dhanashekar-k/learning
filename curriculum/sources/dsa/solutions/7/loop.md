# 7. Reverse Integer: model 7-step loop

[LeetCode 7](https://leetcode.com/problems/reverse-integer/) · Day 42, coverage set · Tools allowed: Days 1 to 42 (digit manipulation and overflow checks, Day 36 coverage).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- −2^31 ≤ x ≤ 2^31 − 1; the result must also fit in 32 bits, else return 0; the intended setting cannot store 64-bit values [Likely].
- O(number of digits) = O(10) [Certain].

**Common wrong turn here:** checking overflow after building the full reversed number, which assumes 64-bit storage.

## 2. Contract
- **Input:** x.
- **Output:** x with its decimal digits reversed (sign kept), or 0 if that falls outside [−2^31, 2^31 − 1] [Certain].
- **Edge cases the output must handle:**
  - trailing zeros (120 → 21);
  - negative numbers;
  - overflow on reversal.

**Common wrong turn here:** using Python's `%` and `//` on negatives, which round towards minus infinity.

## 3. Brute force
Reverse the string of |x|, restore the sign, convert back, and return 0 if out of range. Time O(d), space O(d) [Certain].

**Common wrong turn here:** reversing the "−" sign along with the digits.

## 4. Target complexity
O(d) time, O(1) space [Certain].

**Common wrong turn here:** none at this size; the point is the overflow check.

## 5. Redundancy
> The string version builds an arbitrary-size result and checks it afterwards, though digits can be popped and pushed one at a time, and the 32-bit bound can be checked before each push using only 32-bit-safe comparisons.

**Common wrong turn here:** calling the string method wrong; it is correct in Python, but it relies on holding out-of-range values, which the follow-up forbids.

## 6. Tool and invariant
> Work on |x| and the sign separately; before `rev = rev · 10 + d`, ensure `rev < LIMIT // 10` or `rev == LIMIT // 10 and d ≤ LIMIT % 10`, where LIMIT is 2^31 − 1 for positive results and 2^31 for negative ones.

**Common wrong turn here:** using the same limit for both signs.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `sign`, `n = |x|`, `limit` by sign.
2. Pop digits from n; check the bound before pushing.
3. Return `sign · rev`.

| Input | Expected | What it catches |
|---|---|---|
| `x = 123` | `321` | the ordinary case |
| `x = -123` | `-321` | negative |
| `x = 120` | `21` | trailing zero |
| `x = 1534236469` | `0` | overflow |
| `x = -2147483648` | `0` | the most negative value |
| `x = 1463847412` | `2147483641` | just under the limit |

**Common wrong turn here:** no just-under-the-limit test.

## If you got stuck
- **At step 3:** a comprehension gap. Reverse 1534236469 by hand and compare with 2^31 − 1.
- **At step 5:** the real algorithmic difficulty here is small: check before multiplying by 10.
- **At step 7:** an implementation problem. Separate the sign; different limits for each sign.
