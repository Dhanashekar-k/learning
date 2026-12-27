# 191. Number of 1 Bits: model 7-step loop

[LeetCode 191](https://leetcode.com/problems/number-of-1-bits/) · Day 42, coverage set · Tools allowed: Days 1 to 42 (bit tricks, Day 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 2^31 − 1 [Likely].
- Any method is O(31); Kernighan's trick is O(number of set bits) [Certain].

**Common wrong turn here:** counting bits of the decimal representation.

## 2. Contract
- **Input:** n.
- **Output:** the number of set bits in n's binary representation [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - a power of two;
  - all 31 low bits set.

**Common wrong turn here:** off-by-one when looping over bit positions.

## 3. Brute force
Convert to a binary string and count "1" characters. Time O(31), space O(31) [Certain].

**Common wrong turn here:** forgetting the "0b" prefix (harmless for counting ones, but not for other uses).

## 4. Target complexity
O(number of set bits) [Certain].

**Common wrong turn here:** none at this size; the follow-up asks about many calls.

## 5. Redundancy
> Checking every bit position wastes steps on zeros, though `n & (n − 1)` clears exactly the lowest set bit, so a loop of that operation runs once per set bit.

**Common wrong turn here:** "positions repeat" without the lowest-set-bit trick.

## 6. Tool and invariant
> Each iteration `n &= n − 1` removes one set bit; the number of iterations until n = 0 is the popcount.

**Common wrong turn here:** using `n − 1` alone without the AND.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `count = 0`.
2. While n: `n &= n − 1`, `count += 1`.
3. Return count.

| Input | Expected | What it catches |
|---|---|---|
| `n = 11` | `3` | the ordinary case |
| `n = 128` | `1` | power of two |
| `n = 2147483645` | `30` | many bits |
| `n = 1` | `1` | smallest input |
| `n = 2147483647` | `31` | all bits set |

**Common wrong turn here:** no all-ones test.

## If you got stuck
- **At step 3:** a comprehension gap. Write 11 in binary.
- **At step 5:** the real algorithmic difficulty here is small: n & (n − 1) clears the lowest set bit.
- **At step 7:** an implementation problem. Loop until n is 0.
