# 78. Subsets: model 7-step loop

[LeetCode 78](https://leetcode.com/problems/subsets/) · Day 19, core · Tools allowed: Days 1 to 19 (backtracking, Day 19).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 to 10 distinct integers within ±10 [Likely].
- The output itself has 2^n subsets with total length n·2^(n−1), about 5000 numbers at n = 10; any correct method is Θ(n·2^n), and that is fine [Certain].

**Common wrong turn here:** looking for a polynomial algorithm; the output size rules it out.

## 2. Contract
- **Input:** `nums`, distinct.
- **Output:** every subset exactly once (including the empty set), in any order [Certain].
- **Edge cases the output must handle:**
  - one element;
  - negative values;
  - the empty subset must be present.

**Common wrong turn here:** forgetting the empty subset.

## 3. Brute force
Count from 0 to 2^n − 1 and read each number's bits as "take / skip" for each index. Time O(n·2^n), space O(n·2^n) for the output [Certain].

**Common wrong turn here:** generating permutations and deduplicating, which is n! work.

## 4. Target complexity
O(n·2^n), the output size [Certain].

**Common wrong turn here:** trying to beat the output size.

## 5. Redundancy
> Nothing is wasted asymptotically, but the bit loop re-reads every bit of every mask, though a decision tree that fixes one element at a time builds each subset from its parent's prefix.

**Common wrong turn here:** claiming the brute force is slow; it is optimal up to constants, and the backtracking form matters because it generalises.

## 6. Tool and invariant
> Backtracking over indices: `path` holds a subset of `nums[:i]`; at index i either add `nums[i]` and recurse, or skip it and recurse; when i reaches n, record a copy of `path`.

**Common wrong turn here:** appending `path` itself instead of a copy, so every recorded subset ends up empty.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `out = []`, `path = []`.
2. `go(i)`: if `i == n`, record `path[:]`; else append `nums[i]`, `go(i + 1)`, pop, `go(i + 1)`.
3. Return `out`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3]` | `[[], [1], [2], [1, 2], [3], [1, 3], [2, 3], [1, 2, 3]]` | the ordinary case |
| `nums = [0]` | `[[], [0]]` | one element |
| `nums = [5, -1]` | `[[], [5], [-1], [5, -1]]` | negative values |
| `nums = [1, 2]` | `[[], [1], [2], [1, 2]]` | two elements |

**Common wrong turn here:** comparing outputs in a fixed order; the checker compares them as sets.

## If you got stuck
- **At step 3:** a comprehension gap. List the subsets of `[1, 2]` by hand.
- **At step 5:** the real algorithmic difficulty here is small: one take-or-skip decision per element.
- **At step 7:** an implementation problem. Record a copy, and undo the append after the "take" branch.
