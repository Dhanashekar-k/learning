# 137. Single Number II: model 7-step loop

[LeetCode 137](https://leetcode.com/problems/single-number-ii/) · Day 36 · Tools allowed: Days 1 to 36 (bit counting, Day 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 3·10^4; every value is a 32-bit signed integer; each appears three times except one, which appears once [Likely].
- O(n) time and O(1) extra space are asked for [Likely].

**Common wrong turn here:** XOR of everything, which works for pairs but not triples.

## 2. Contract
- **Input:** `nums`.
- **Output:** the value that appears exactly once [Certain].
- **Edge cases the output must handle:**
  - a negative answer (bit 31 set);
  - −2^31;
  - a single element.

**Common wrong turn here:** returning a large positive number for a negative answer, because Python integers have no 32-bit wraparound.

## 3. Brute force
Count occurrences and return the value with count 1. Time O(n), space O(n) [Certain].

**Common wrong turn here:** sorting and comparing neighbours without handling the single element at the end.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** accepting the counter's O(n) space when the question asks for O(1).

## 5. Redundancy
> A counter stores every value, though in each bit position the triples contribute a multiple of 3 ones, so the count of ones mod 3 in each of the 32 positions reveals the single value's bit.

**Common wrong turn here:** "counting needs memory" without counting per bit.

## 6. Tool and invariant
> For each bit position b, count how many numbers have bit b set; `count % 3` is the single number's bit b; finally reinterpret bit 31 as the sign.

**Common wrong turn here:** forgetting to convert the 32-bit pattern back to a negative Python int.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For b in 0..31, count set bits across all numbers (using `x & 0xFFFFFFFF`).
2. Set bit b of the result when the count mod 3 is 1.
3. If bit 31 is set, subtract 2^32.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [2, 2, 3, 2]` | `3` | the ordinary case |
| `nums = [0, 1, 0, 1, 0, 1, 99]` | `99` | larger answer |
| `nums = [-2, -2, 1, 1, 4, 1, 4, 4, -4, -2]` | `-4` | negative answer |
| `nums = [5]` | `5` | one element |
| `nums = [-1, -1, -1, -2147483648]` | `-2147483648` | minimum 32-bit value |

**Common wrong turn here:** no negative answer.

## If you got stuck
- **At step 3:** a comprehension gap. Write 2, 2, 3, 2 in binary and count each column.
- **At step 5:** the real algorithmic difficulty. Why do the triples vanish mod 3 in every column?
- **At step 7:** an implementation problem. Mask to 32 bits; restore the sign at the end.
