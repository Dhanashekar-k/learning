# 260. Single Number III: model 7-step loop

[LeetCode 260](https://leetcode.com/problems/single-number-iii/) · Day 36 · Tools allowed: Days 1 to 36 (XOR and lowest set bit, Day 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 3·10^4; 32-bit signed values; exactly two values appear once and every other value twice [Likely].
- O(n) time, O(1) extra space [Likely].

**Common wrong turn here:** stopping at the XOR of everything, which gives a ^ b, not a and b.

## 2. Contract
- **Input:** `nums`.
- **Output:** the two values that appear once, in any order [Certain].
- **Edge cases the output must handle:**
  - negative values, including −2^31;
  - the two singles differ only in the sign bit;
  - n = 2.

**Common wrong turn here:** assuming the answer must be sorted (any order is accepted).

## 3. Brute force
Count occurrences and return the values with count 1. Time O(n), space O(n) [Certain].

**Common wrong turn here:** pairwise comparisons, O(n^2).

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** a set of seen values, O(n) space.

## 5. Redundancy
> The counter stores every value, though XOR-ing everything leaves a ^ b, and any bit where a and b differ splits all numbers into two groups that each contain exactly one single and whole pairs.

**Common wrong turn here:** "need memory to separate them" without the splitting bit.

## 6. Tool and invariant
> Let x = XOR of all; take its lowest set bit `low = x & −x`; XOR separately the numbers with that bit set and those without, giving the two singles.

**Common wrong turn here:** using the highest set bit with Python's unbounded ints, which can pick a bit beyond 31 for negatives.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `x = XOR of all`.
2. `low = x & −x`; `a = XOR of numbers with (num & low)`.
3. Return `[a, x ^ a]`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 1, 3, 2, 5]` | `[3, 5]` | the ordinary case |
| `nums = [-1, 0]` | `[-1, 0]` | negative and zero |
| `nums = [0, 1]` | `[0, 1]` | n = 2 |
| `nums = [2, 2, -2147483648, 2147483647]` | `[-2147483648, 2147483647]` | extreme values |
| `nums = [4, 1, 2, 1, 2, 3]` | `[3, 4]` | singles at the start |

**Common wrong turn here:** comparing order; the checker sorts.

## If you got stuck
- **At step 3:** a comprehension gap. XOR the first test's numbers and look at the result in binary.
- **At step 5:** the real algorithmic difficulty. Pick one bit where the two singles differ and split by it.
- **At step 7:** an implementation problem. `x & −x` works for negative x in Python.
