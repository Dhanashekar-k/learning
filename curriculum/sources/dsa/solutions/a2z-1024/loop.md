# Maximum XOR of two numbers in an array: model 7-step loop

[Maximum XOR of Two Numbers in an Array (LeetCode 421, Striver A2Z item)](https://leetcode.com/problems/maximum-xor-of-two-numbers-in-an-array/) · Day 36, optional · Tools allowed: Days 1 to 36 (bits, Day 36; tries, Day 26)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 2 · 10^5, values < 2^31 [Likely].
- A bitwise trie or prefix sets give O(31 n) [Certain].

**Common wrong turn here:** taking the two largest numbers.

## 2. Contract
- **Input:** `nums`.
- **Output:** max nums[i] ^ nums[j] (i may equal j, giving 0) [Certain].
- **Edge cases the output must handle:**
  - one number (0);
  - all equal (0);
  - high bit set in only one number.

**Common wrong turn here:** excluding i = j (only matters for n = 1).

## 3. Brute force
Check every pair. Time O(n²), space O(1) [Certain].

**Common wrong turn here:** skipping pairs with i > j only (fine) or all pairs with i = j (wrong for n = 1).

## 4. Target complexity
O(31 n) [Certain].

**Common wrong turn here:** nothing much faster.

## 5. Redundancy
> Pairs are compared blindly, though XOR is decided from the highest bit down, so for each number the best partner is found by preferring the opposite bit at each level, which a bitwise trie answers in 31 steps.

**Common wrong turn here:** not naming the greedy high-bit choice.

## 6. Tool and invariant
> Walking the trie from bit 30 down, taking the opposite child whenever it exists maximises the XOR prefix, because one higher bit outweighs all lower bits.

**Common wrong turn here:** building the trie from the low bit.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Insert all numbers into a trie of 31 levels (arrays of children).
2. For each number, walk preferring the opposite bit, accumulating the XOR.
3. Return the max.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 10, 5, 25, 2, 8]` | `28` | the ordinary case |
| `nums = [14, 70, 53, 83, 49, 91, 36, 80, 92, 51, 66, 70]` | `127` | larger |
| `nums = [0]` | `0` | one number |
| `nums = [1, 2]` | `3` | two numbers |

**Common wrong turn here:** no one-number test.

## If you got stuck
- **At step 3:** a comprehension gap. Which pair gives 28 in the first test?
- **At step 5:** the real algorithmic difficulty. Why does the highest differing bit decide?
- **At step 7:** an implementation problem. Prefer the opposite child at each level.
