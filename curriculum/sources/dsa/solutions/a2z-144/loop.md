# Single Number - II: model 7-step loop

[Single Number II (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/single-number---ii?category=problems&source=strivers-a2z-dsa-sheet) · Day 36, optional · Tools allowed: Days 1 to 36 (bits and number theory, Day 36)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here (LeetCode 137's): every value appears three times except one, which appears once; 32-bit signed values; signature `singleNumber(self, nums)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 3 · 10^4, values in 32-bit signed range [Unclear].
- O(n) time and O(1) space is the expected follow-up [Likely].

**Common wrong turn here:** XOR of everything (that cancels pairs, not triples).

## 2. Contract
- **Input:** `nums`.
- **Output:** the value that appears once [Certain].
- **Edge cases the output must handle:**
  - negative single value;
  - one element;
  - zeros.

**Common wrong turn here:** returning an unsigned value for a negative answer.

## 3. Brute force
Count values with a hash map. Time O(n), space O(n) [Certain].

**Common wrong turn here:** sorting and checking neighbours without care at the ends (works, O(n log n)).

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** O(n) with a hash map (extra space).

## 5. Redundancy
> The hash map stores every value, though each bit position's count of ones is 3a + b where b is the single's bit, so counting mod 3 per bit needs only constant space.

**Common wrong turn here:** not naming counts mod 3.

## 6. Tool and invariant
> ones and twos hold, per bit, whether that bit's count mod 3 is 1 or 2; x updates ones = (ones ^ x) & ~twos, then twos = (twos ^ x) & ~ones, and after all elements ones is the single value.

**Common wrong turn here:** updating twos before ones.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. ones = twos = 0.
2. For each x: update ones, then twos.
3. Return ones.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [2, 2, 3, 2]` | `3` | the ordinary case |
| `nums = [0, 1, 0, 1, 0, 1, 99]` | `99` | larger value |
| `nums = [-2, -2, -2, -7]` | `-7` | negative |
| `nums = [5]` | `5` | one element |

**Common wrong turn here:** no negative test.

## If you got stuck
- **At step 3:** a comprehension gap. Count ones per bit position for the first test.
- **At step 5:** the real algorithmic difficulty. What does each bit's count look like mod 3?
- **At step 7:** an implementation problem. Two masks hold the count mod 3.
