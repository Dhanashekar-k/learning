# 46. Permutations: model 7-step loop

[LeetCode 46](https://leetcode.com/problems/permutations/) · Day 19, core · Tools allowed: Days 1 to 19 (backtracking, Day 19).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 6 distinct integers within ±10 [Likely].
- The output has n! lists of length n (720 · 6 numbers at most); Θ(n·n!) is unavoidable and fine [Certain].

**Common wrong turn here:** worrying about speed; the task is generating each permutation exactly once.

## 2. Contract
- **Input:** `nums`, distinct.
- **Output:** all n! orderings, any order [Certain].
- **Edge cases the output must handle:**
  - one element;
  - two elements;
  - negative values.

**Common wrong turn here:** producing subsets or combinations (unordered) instead of orderings.

## 3. Brute force
Generate all n^n sequences of indices and keep those with no repeated index. Time O(n·n^n), space O(n·n!) for the output [Certain].

**Common wrong turn here:** building permutations as strings and splitting them, which breaks on negative or multi-digit numbers.

## 4. Target complexity
O(n·n!) [Certain].

**Common wrong turn here:** trying to generate them without tracking which elements are used.

## 5. Redundancy
> The brute force builds n^n sequences and discards almost all of them, though tracking which elements are already used means only unused ones are ever tried at each position.

**Common wrong turn here:** "too many sequences" without the used-set idea.

## 6. Tool and invariant
> Backtracking with a `used` array: `path` is a sequence of distinct elements; at each step try every unused element, mark it, recurse, then unmark it; when `path` has n elements, record a copy.

**Common wrong turn here:** forgetting to unmark after the recursive call, so later branches see stale state.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `used = [False] * n`, `path = []`.
2. `go()`: if `len(path) == n`, record a copy; else for each unused i: mark, append, `go()`, pop, unmark.
3. Return the records.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3]` | `[[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]]` | the ordinary case |
| `nums = [0, 1]` | `[[0, 1], [1, 0]]` | two elements |
| `nums = [1]` | `[[1]]` | one element |
| `nums = [-1, 5]` | `[[-1, 5], [5, -1]]` | negative values |

**Common wrong turn here:** comparing output order; the checker compares as sets of sequences.

## If you got stuck
- **At step 3:** a comprehension gap. List the permutations of `[1, 2, 3]` by fixing the first element.
- **At step 5:** the real algorithmic difficulty here is small: track what is used.
- **At step 7:** an implementation problem. Undo both the append and the mark.
