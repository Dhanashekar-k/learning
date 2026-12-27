# 179. Largest Number: model 7-step loop

[LeetCode 179](https://leetcode.com/problems/largest-number/) · Day 13, optional · Tools allowed: Days 1 to 13 (sorting, intervals and sweeping, Day 13)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 100; values 0 to 10^9 [Likely].
- Sorting with a pairwise comparator is O(n log n · L) [Certain].

**Common wrong turn here:** sorting numerically or lexicographically, which fails on [3, 30].

## 2. Contract
- **Input:** `nums`.
- **Output:** the largest number formed by concatenating all values in some order, as a string [Certain].
- **Edge cases the output must handle:**
  - all zeros ("0", not "00");
  - prefix relationships like 3 and 30;
  - one value.

**Common wrong turn here:** returning a string with leading zeros.

## 3. Brute force
Try every permutation and keep the largest concatenation. Time O(n! · n L), space O(n L) [Certain].

**Common wrong turn here:** comparing concatenations as strings of different lengths (all permutations have the same length, so string comparison works here).

## 4. Target complexity
O(n log n · L) [Certain].

**Common wrong turn here:** trying to define a numeric key.

## 5. Redundancy
> Trying every order ignores that the best order is a sort under the comparison 'a before b when a + b > b + a', which is a total order on these strings.

**Common wrong turn here:** not naming the pairwise comparator.

## 6. Tool and invariant
> Sort strings with cmp(a, b) = −1 if a + b > b + a; join; map an all-zero result to "0".

**Common wrong turn here:** forgetting the all-zero case.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Convert to strings.
2. Sort with the concatenation comparator.
3. Join and fix leading zeros.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [10, 2]` | `"210"` | the ordinary case |
| `nums = [3, 30, 34, 5, 9]` | `"9534330"` | prefix trap |
| `nums = [0, 0]` | `"0"` | all zeros |
| `nums = [1]` | `"1"` | one value |
| `nums = [121, 12]` | `"12121"` | subtle prefix |

**Common wrong turn here:** no all-zeros test.

## If you got stuck
- **At step 3:** a comprehension gap. Order 3 and 30 by trying both concatenations.
- **At step 5:** the real algorithmic difficulty. What comparison decides two neighbours?
- **At step 7:** an implementation problem. Collapse a leading zero result.
