# 4 Sum: model 7-step loop

[4Sum (LeetCode 18, Striver A2Z item)](https://leetcode.com/problems/4sum/) · Day 4, optional · Tools allowed: Days 1 to 4 (two pointers, Day 4; hash maps, Day 3); Python's sort from the fluency course

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 200; values and target within ±10^9 [Likely].
- Four nested loops are 1.6·10^9/24 ≈ 6.7·10^7 quadruples: slow in Python; sorting plus two pointers is O(n^3) = 8·10^6 [Certain].

**Common wrong turn here:** returning duplicate quadruples in different orders.

## 2. Contract
- **Input:** `nums`, `target`.
- **Output:** all unique quadruples [a, b, c, d] of values at distinct indices summing to target, in any order [Certain].
- **Edge cases the output must handle:**
  - many duplicates (e.g. all 2s);
  - no solution;
  - sums beyond 32 bits (fine in Python).

**Common wrong turn here:** treating value-equal quadruples from different indices as different answers.

## 3. Brute force
All index quadruples i < j < k < l; add the sorted value tuple to a set. Time O(n^4), space O(answers) [Certain].

**Common wrong turn here:** adding unsorted tuples to the set.

## 4. Target complexity
O(n^3) [Certain].

**Common wrong turn here:** O(n^2) pair-sum hashing, which is hard to deduplicate correctly.

## 5. Redundancy
> The innermost two loops search for a pair with a known sum, though in a sorted array two pointers find all such pairs in linear time.

**Common wrong turn here:** not naming the reduction to 2Sum.

## 6. Tool and invariant
> After sorting, fix i < j (skipping repeated values), then move lo and hi inward: sum too small → lo++, too large → hi−−, equal → record and skip repeats on both sides.

**Common wrong turn here:** skipping duplicates of j relative to the start of the array instead of relative to i + 1.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort.
2. Loop i and j with duplicate skips; two pointers for the rest.
3. Return the list.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 0, -1, 0, -2, 2], target = 0` | `[[-2, -1, 1, 2], [-2, 0, 0, 2], [-1, 0, 0, 1]]` | the ordinary case |
| `nums = [2, 2, 2, 2, 2], target = 8` | `[[2, 2, 2, 2]]` | all duplicates |
| `nums = [1, 2, 3], target = 6` | `[]` | fewer than four |
| `nums = [1000000000, 1000000000, 1000000000, 1000000000], target = -294967296` | `[]` | no 32-bit overflow in Python |

**Common wrong turn here:** no all-duplicates test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the three quadruples of the first test.
- **At step 5:** the real algorithmic difficulty. Which two loops can two pointers replace?
- **At step 7:** an implementation problem. Skip repeats at every level.
