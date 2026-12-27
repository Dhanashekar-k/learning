# 136. Single Number: model 7-step loop

[LeetCode 136](https://leetcode.com/problems/single-number/) · Day 42, coverage set · Tools allowed: Days 1 to 42 (XOR, Day 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 3·10^4; values within ±3·10^4; every value appears twice except one [Likely].
- O(n) time and O(1) extra space are asked for [Likely].

**Common wrong turn here:** a hash set or counter, which uses O(n) space.

## 2. Contract
- **Input:** `nums`.
- **Output:** the value that appears once [Certain].
- **Edge cases the output must handle:**
  - one element;
  - negative values;
  - the single value is 0.

**Common wrong turn here:** assuming the array is sorted.

## 3. Brute force
Count occurrences and return the value with count 1. Time O(n), space O(n) [Certain].

**Common wrong turn here:** nested loops, O(n^2).

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** sorting, O(n log n).

## 5. Redundancy
> Counting stores every value, though pairs cancel under XOR (x ^ x = 0), so XOR-ing everything leaves only the single value.

**Common wrong turn here:** "need to remember values" without the cancellation.

## 6. Tool and invariant
> The running XOR equals the XOR of the values seen an odd number of times so far; at the end only the single value is odd.

**Common wrong turn here:** starting the accumulator at something other than 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `x = 0`.
2. XOR every value into x.
3. Return x.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [2, 2, 1]` | `1` | the ordinary case |
| `nums = [4, 1, 2, 1, 2]` | `4` | single at the start |
| `nums = [1]` | `1` | one element |
| `nums = [-1, -1, -2]` | `-2` | negatives |
| `nums = [0, 5, 5]` | `0` | single zero |

**Common wrong turn here:** no negative test.

## If you got stuck
- **At step 3:** a comprehension gap. XOR the first test's values in binary.
- **At step 5:** the real algorithmic difficulty here is small: XOR cancels pairs.
- **At step 7:** an implementation problem. Start at 0.
