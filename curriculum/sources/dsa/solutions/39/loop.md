# 39. Combination Sum: model 7-step loop

[LeetCode 39](https://leetcode.com/problems/combination-sum/) · Day 19, core · Tools allowed: Days 1 to 19 (backtracking with a start index, Day 19).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 30 distinct candidates, each from 2 to 40; target from 1 to 40; fewer than 150 combinations in the answer [Likely].
- The answer is small, but a careless search explores the same multiset in many orders; sorting plus pruning keeps the tree small [Certain].

**Common wrong turn here:** generating sequences (orders) and deduplicating at the end.

## 2. Contract
- **Input:** `candidates` (distinct) and `target`.
- **Output:** every multiset of candidates (each usable any number of times) summing to target, each once, in any order [Certain].
- **Edge cases the output must handle:**
  - no combination exists (`[]`);
  - one candidate repeated many times;
  - the target equals a candidate.

**Common wrong turn here:** returning `[2, 3, 2]` and `[2, 2, 3]` as different answers.

## 3. Brute force
Build, for every sum s from 1 to target, the set of sorted tuples that reach s by adding one candidate to a combination for a smaller sum. Exponential output, space likewise [Certain].

**Common wrong turn here:** forgetting to sort before storing, which keeps duplicates.

## 4. Target complexity
Output-sensitive: proportional to the size of the search tree with pruning [Certain].

**Common wrong turn here:** expecting a polynomial bound.

## 5. Redundancy
> Exploring candidates in any order reaches each multiset once per ordering, though choosing candidates in non-decreasing index order (a start index) reaches each multiset exactly once.

**Common wrong turn here:** "duplicates appear" without the start-index rule.

## 6. Tool and invariant
> Backtracking `go(start, remaining)` over sorted candidates keeps `path` a non-decreasing sequence of indices whose last index is at most `start`: try each `i ≥ start`, recurse with `go(i, remaining − c[i])` (same i, because reuse is allowed), and stop the loop as soon as `c[i] > remaining`.

**Common wrong turn here:** recursing with `i + 1`, which forbids reuse (that is Combination Sum II).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort candidates; `out = []`, `path = []`.
2. `go(start, rem)`: if `rem == 0` record a copy; for i from start: if `c[i] > rem` break; append, `go(i, rem − c[i])`, pop.
3. `go(0, target)`; return `out`.

| Input | Expected | What it catches |
|---|---|---|
| `candidates = [2, 3, 6, 7], target = 7` | `[[2, 2, 3], [7]]` | the ordinary case |
| `candidates = [2, 3, 5], target = 8` | `[[2, 2, 2, 2], [2, 3, 3], [3, 5]]` | several answers |
| `candidates = [2], target = 1` | `[]` | impossible |
| `candidates = [3], target = 9` | `[[3, 3, 3]]` | one candidate reused |
| `candidates = [5, 10], target = 3` | `[]` | every candidate too large |

**Common wrong turn here:** comparing output order; the checker compares sets of multisets.

## If you got stuck
- **At step 3:** a comprehension gap. List the combinations for the first test by hand.
- **At step 5:** the real algorithmic difficulty. A start index turns orderings into combinations.
- **At step 7:** an implementation problem. Recurse with `i` (not `i + 1`), and break once candidates exceed the remainder.
