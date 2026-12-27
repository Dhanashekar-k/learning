# 216. Combination Sum III: model 7-step loop

[LeetCode 216](https://leetcode.com/problems/combination-sum-iii/) · Test 3, cold · Best tool: backtracking with a start index and pruning, taught on Day 19.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- `2 ≤ k ≤ 9`; `1 ≤ n ≤ 60`; numbers come from 1 to 9, each used at most once [Likely].
- Only 2^9 = 512 subsets of 1..9 exist: anything works; the exercise is clean pruning [Certain].

**Common wrong turn here:** allowing repeated numbers.

## 2. Contract
- **Input:** k and n.
- **Output:** every set of exactly k distinct numbers from 1 to 9 summing to n, any order [Certain].
- **Edge cases the output must handle:**
  - impossible sums (too small or too large for k numbers);
  - k = 9 (only 1 to 9, sum 45).

**Common wrong turn here:** returning combinations of the wrong size.

## 3. Brute force
Enumerate all 512 subsets of 1..9 and keep those with size k and sum n. Time O(9·2^9), space O(1) besides the output [Certain].

**Common wrong turn here:** permutations instead of subsets.

## 4. Target complexity
O(C(9, k)·k) at most; constant in practice [Certain].

**Common wrong turn here:** looking for something asymptotically better; the input space is fixed.

## 5. Redundancy
> The brute force tries subsets of the wrong size or with sums already past n, though a branch can stop as soon as the next number exceeds what remains or k numbers have been chosen.

**Common wrong turn here:** "512 is small, so no thinking needed"; the pruning is the skill being tested.

## 6. Tool and invariant
> Backtracking `go(start, remaining)` with `path` increasing: try numbers `x ≥ start`, break when `x > remaining`, recurse with `x + 1`, and record when `path` has k numbers and `remaining == 0`.

**Common wrong turn here:** recording paths of length k with a non-zero remainder.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `go(1, n)`.
2. If `len(path) == k`: record when `remaining == 0`; return.
3. For x from start to 9: break if `x > remaining`; append, `go(x + 1, remaining − x)`, pop.

| Input | Expected | What it catches |
|---|---|---|
| `k = 3, n = 7` | `[[1, 2, 4]]` | the ordinary case |
| `k = 3, n = 9` | `[[1, 2, 6], [1, 3, 5], [2, 3, 4]]` | several answers |
| `k = 4, n = 1` | `[]` | sum too small |
| `k = 9, n = 45` | `[[1, 2, 3, 4, 5, 6, 7, 8, 9]]` | all numbers |
| `k = 2, n = 18` | `[]` | sum too large |

**Common wrong turn here:** comparing order; the checker sorts.

## If you got stuck
- **At step 3:** a comprehension gap. List the answers for `k = 3, n = 9` by hand.
- **At step 5:** the real algorithmic difficulty here is small: increasing numbers, prune by remainder and size.
- **At step 7:** an implementation problem. Check the size before looping, and recurse with `x + 1`.
