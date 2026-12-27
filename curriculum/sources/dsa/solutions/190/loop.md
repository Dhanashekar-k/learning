# 190. Reverse Bits: model 7-step loop

[LeetCode 190](https://leetcode.com/problems/reverse-bits/) · Day 36 · Tools allowed: Days 1 to 36 (bit manipulation, Day 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- The input is a 32-bit unsigned integer given as a Python int in 0..2^32 − 1 [Likely].
- Any method is O(32); the follow-up asks how to optimise for many calls [Likely].

**Common wrong turn here:** reversing the decimal digits.

## 2. Contract
- **Input:** n, a 32-bit unsigned value.
- **Output:** the value whose bit i equals n's bit 31 − i [Certain].
- **Edge cases the output must handle:**
  - n = 0;
  - n = 1 (becomes 2^31);
  - all 32 bits set.

**Common wrong turn here:** dropping leading zeros, which reverses fewer than 32 bits.

## 3. Brute force
Format n as a 32-character binary string, reverse it, parse it back. Time O(32), space O(32) [Certain].

**Common wrong turn here:** `bin(n)[2:][::-1]` without zero-padding to 32 bits.

## 4. Target complexity
O(32) bit operations; O(log 32) = 5 mask steps with divide and conquer [Certain].

**Common wrong turn here:** worrying about Python's unbounded ints; mask to 32 bits where needed.

## 5. Redundancy
> The string version builds and parses text for a fixed-width bit permutation, though the same result comes from moving one bit at a time with shifts, or from swapping halves, quarters, … with five masks.

**Common wrong turn here:** claiming the string version is asymptotically slower; both are O(32), the gain is a constant factor and no text conversion.

## 6. Tool and invariant
> Repeat 32 times: shift the result left by one and append n's lowest bit, then shift n right; after k steps the result holds n's lowest k bits in reversed order.

**Common wrong turn here:** looping only while n > 0, which stops early and loses the trailing zeros' positions.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `res = 0`.
2. 32 times: `res = (res << 1) | (n & 1)`, `n >>= 1`.
3. Return `res`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 43261596` | `964176192` | the ordinary case |
| `n = 4294967293` | `3221225471` | high bits set |
| `n = 0` | `0` | zero |
| `n = 1` | `2147483648` | low bit becomes the top bit |
| `n = 4294967295` | `4294967295` | all ones |

**Common wrong turn here:** no test where n has few significant bits.

## If you got stuck
- **At step 3:** a comprehension gap. Write 1 as 32 bits and reverse it.
- **At step 5:** the real algorithmic difficulty here is small: exactly 32 shift steps.
- **At step 7:** an implementation problem. Always 32 iterations.
