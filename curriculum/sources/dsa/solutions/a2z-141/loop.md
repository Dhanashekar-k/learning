# Minimum Bit Flips to Convert Number: model 7-step loop

[Minimum Bit Flips to Convert Number (LeetCode 2220, Striver A2Z item)](https://leetcode.com/problems/minimum-bit-flips-to-convert-number/) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ start, goal ≤ 10^9 [Likely].
- XOR plus a popcount, O(1) for 32 bits [Certain].

**Common wrong turn here:** subtracting the two numbers.

## 2. Contract
- **Input:** start, goal.
- **Output:** the number of differing bits [Certain].
- **Edge cases the output must handle:**
  - equal (0);
  - one is 0;
  - different bit lengths.

**Common wrong turn here:** comparing decimal digits.

## 3. Brute force
Compare binary strings padded to the same length. Time O(log max), space O(log max) [Certain].

**Common wrong turn here:** not padding the shorter string.

## 4. Target complexity
O(1) on fixed-width integers [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Building strings only to compare positions repeats what XOR does in one operation: the bits that differ are exactly the set bits of start XOR goal.

**Common wrong turn here:** not naming XOR.

## 6. Tool and invariant
> Each set bit of start ^ goal marks one position that must flip; the answer is its popcount.

**Common wrong turn here:** counting set bits of start and goal separately.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. x = start ^ goal.
2. Count set bits (x.bit_count() or x &= x − 1 loops).
3. Return the count.

| Input | Expected | What it catches |
|---|---|---|
| `start = 10, goal = 7` | `3` | the ordinary case |
| `start = 3, goal = 4` | `3` | all three low bits |
| `start = 0, goal = 0` | `0` | equal |
| `start = 1, goal = 0` | `1` | one bit |

**Common wrong turn here:** no equal test.

## If you got stuck
- **At step 3:** a comprehension gap. Write 10 and 7 in binary.
- **At step 5:** the real algorithmic difficulty. Which single operation marks differing bits?
- **At step 7:** an implementation problem. Count the ones.
