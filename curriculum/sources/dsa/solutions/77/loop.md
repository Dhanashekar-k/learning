# 77. Combinations: model 7-step loop

[LeetCode 77](https://leetcode.com/problems/combinations/) · Day 19, optional · Tools allowed: Days 1 to 19 (backtracking, Day 19)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ k ≤ n ≤ 20 [Likely].
- There are C(n, k) answers, up to 184756; output size dominates [Certain].

**Common wrong turn here:** generating all subsets and filtering by size (2^n work instead of C(n, k)).

## 2. Contract
- **Input:** n, k.
- **Output:** all k-element subsets of 1..n, in any order [Certain].
- **Edge cases the output must handle:**
  - k = n (one answer);
  - k = 1;
  - n = 1.

**Common wrong turn here:** producing permutations (order inside a combination does not matter).

## 3. Brute force
Enumerate all 2^n masks and keep those with k bits. Time O(2^n · n), space O(output) [Certain].

**Common wrong turn here:** masks up to 2^n inclusive.

## 4. Target complexity
O(C(n, k) · k) [Certain].

**Common wrong turn here:** trying to beat the output size.

## 5. Redundancy
> Enumerating every mask visits subsets of the wrong size, though choosing elements in increasing order and stopping when too few numbers remain only ever builds valid combinations.

**Common wrong turn here:** not naming the pruning bound.

## 6. Tool and invariant
> go(start) extends cur with numbers ≥ start; it stops when cur has k numbers, and only tries x while n − x + 1 ≥ k − len(cur).

**Common wrong turn here:** restarting from 1 at each level, which creates duplicates.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. go(1) with cur = [].
2. For x from start to n − (k − len(cur)) + 1: append, recurse with x + 1, pop.
3. Record copies at length k.

| Input | Expected | What it catches |
|---|---|---|
| `n = 4, k = 2` | `[[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]` | the ordinary case |
| `n = 1, k = 1` | `[[1]]` | smallest |
| `n = 3, k = 3` | `[[1, 2, 3]]` | k = n |
| `n = 3, k = 1` | `[[1], [2], [3]]` | k = 1 |

**Common wrong turn here:** no k = n test.

## If you got stuck
- **At step 3:** a comprehension gap. List the combinations for n = 4, k = 2.
- **At step 5:** the real algorithmic difficulty. How does increasing order prevent duplicates?
- **At step 7:** an implementation problem. Prune when too few numbers remain.
