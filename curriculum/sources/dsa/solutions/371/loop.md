# 371. Sum of Two Integers: model 7-step loop

[LeetCode 371](https://leetcode.com/problems/sum-of-two-integers/) · Day 42, coverage set · Tools allowed: Days 1 to 42 (bit manipulation and two's complement, Day 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- −1000 ≤ a, b ≤ 1000; the operators + and − may not be used [Likely].
- Any bitwise method is O(32) [Certain].

**Common wrong turn here:** the carry loop on Python's unbounded integers with a negative operand, which never terminates without a 32-bit mask.

## 2. Contract
- **Input:** a, b.
- **Output:** a + b, computed without + or − [Certain].
- **Edge cases the output must handle:**
  - a negative result;
  - a positive and a negative operand that cancel;
  - zeros.

**Common wrong turn here:** returning the raw 32-bit pattern for a negative result (a large positive number).

## 3. Brute force
Ripple-carry addition: for each of 32 bit positions, compute the sum bit and the carry with a full-adder truth table; finally reinterpret bit 31 as the sign. Time O(32), space O(1) [Certain].

**Common wrong turn here:** forgetting the carry into the next position.

## 4. Target complexity
O(32) [Certain].

**Common wrong turn here:** converting to strings.

## 5. Redundancy
> Adding bit by bit handles one position per step, though XOR gives all sum bits without carries at once and (a AND b) << 1 gives all carries at once, so repeating these two word operations until no carry remains finishes in at most 32 rounds.

**Common wrong turn here:** "bits are added one at a time" without the word-level XOR / AND split.

## 6. Tool and invariant
> Keep `a + b` unchanged while moving carries: `a, b = (a ^ b) & M, ((a & b) << 1) & M` with M = 2^32 − 1; when b = 0, a holds the 32-bit sum, and values ≥ 2^31 are negative.

**Common wrong turn here:** masking only one of the two values.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Mask both inputs to 32 bits.
2. Loop while b: compute the new pair as above.
3. Return a if a < 2^31, else a with its bits above 31 set (`~(a ^ M)`).

| Input | Expected | What it catches |
|---|---|---|
| `a = 1, b = 2` | `3` | the ordinary case |
| `a = 2, b = 3` | `5` | a carry |
| `a = -1, b = 1` | `0` | cancellation with a negative |
| `a = -1000, b = -1000` | `-2000` | negative result |
| `a = 0, b = 0` | `0` | zeros |
| `a = -12, b = 5` | `-7` | mixed signs |

**Common wrong turn here:** no negative result in the tests.

## If you got stuck
- **At step 3:** a comprehension gap. Add 2 and 3 in binary by hand.
- **At step 5:** the real algorithmic difficulty. XOR is the sum without carries; AND shifted left is the carry.
- **At step 7:** an implementation problem. Mask to 32 bits and convert the sign at the end.
