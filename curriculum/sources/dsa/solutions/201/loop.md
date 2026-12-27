# 201. Bitwise AND of Numbers Range: model 7-step loop

[LeetCode 201](https://leetcode.com/problems/bitwise-and-of-numbers-range/) · Day 36 · Tools allowed: Days 1 to 36 (bit manipulation, Day 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ left ≤ right ≤ 2^31 − 1 [Likely].
- The range can hold 2·10^9 numbers, so AND-ing them one by one is too slow; O(31) bit steps [Certain].

**Common wrong turn here:** looping from left to right.

## 2. Contract
- **Input:** left, right.
- **Output:** the AND of every integer in [left, right] [Certain].
- **Edge cases the output must handle:**
  - left == right;
  - left = 0;
  - a range crossing a power of two (answer 0 above that bit).

**Common wrong turn here:** AND-ing only left and right.

## 3. Brute force
AND every number in the range. Time O(right − left), space O(1) [Certain].

**Common wrong turn here:** not stopping early once the running AND becomes 0.

## 4. Target complexity
O(log right) [Certain].

**Common wrong turn here:** counting per bit how many numbers have it set.

## 5. Redundancy
> AND-ing every number ignores that any bit below the highest bit where left and right differ takes both values somewhere in the range, so the answer is just the common binary prefix of left and right.

**Common wrong turn here:** "too many numbers" without the common-prefix argument.

## 6. Tool and invariant
> Shift left and right right together until they are equal, counting the shifts; the answer is that common prefix shifted back.

**Common wrong turn here:** shifting only one of them.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `shift = 0`.
2. While left < right: shift both right by one, `shift += 1`.
3. Return `left << shift`.

| Input | Expected | What it catches |
|---|---|---|
| `left = 5, right = 7` | `4` | the ordinary case |
| `left = 0, right = 0` | `0` | zero |
| `left = 1, right = 2147483647` | `0` | huge range |
| `left = 6, right = 6` | `6` | single number |
| `left = 12, right = 15` | `12` | shared high bits |

**Common wrong turn here:** no single-number test.

## If you got stuck
- **At step 3:** a comprehension gap. Write 5, 6, 7 in binary and AND them.
- **At step 5:** the real algorithmic difficulty. Which bits survive once the numbers differ in a higher bit?
- **At step 7:** an implementation problem. Shift both numbers together.
