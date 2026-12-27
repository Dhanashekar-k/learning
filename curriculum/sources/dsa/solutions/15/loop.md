# 15. 3Sum: model 7-step loop

[LeetCode 15](https://leetcode.com/problems/3sum/) · Day 4, core · Tools allowed: Days 1 to 4 (sorting, hash sets, converging two pointers).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n between 3 and 3000; values in [-10^5, 10^5] [Likely].
- n^3/6 = 4.5·10^9 triples is impossible; n^2 = 9·10^6 fits, n^2 log n is borderline in Python [Certain].
- Sorting (O(n log n)) is free compared with the O(n^2) budget [Certain].

**Common wrong turn here:** aiming for O(n log n); no known general method beats roughly n^2 for 3Sum, and the budget does not ask for it.

## 2. Contract
- **Input:** a list `nums`.
- **Output:** every distinct triple of values `[a, b, c]` taken from three different positions with `a + b + c == 0`; each value triple once, in any order [Certain].
- **Edge cases the output must handle:**
  - all zeros (`[0, 0, 0, 0]` gives one triple);
  - no triple at all;
  - many duplicates of a value that appears in several triples;
  - a value used twice in one triple (`[-2, 1, 1]`) is fine if it occurs twice.

**Common wrong turn here:** returning index triples, or the same value triple several times.

## 3. Brute force
Try all index triples and keep the sorted value triples that sum to 0 in a set. Time O(n^3), space O(answer) [Certain].

**Common wrong turn here:** deduplicating by index rather than by sorted values, which keeps `[-1, 0, 1]` and `[0, -1, 1]` as different triples.

## 4. Target complexity
O(n^2) [Certain].

**Common wrong turn here:** believing hashing inside the double loop makes it O(n); fixing two values and looking up the third is still O(n^2).

## 5. Redundancy
> For each fixed first value, the brute force tries every pair of the remaining values, though in sorted data that inner two-sum takes one converging pass.

**Common wrong turn here:** naming the duplicates as the waste; deduplication is a correctness detail, the inner pair loop is the cost.

## 6. Tool and invariant
> Sort, fix `i`, and run converging pointers on `i + 1 .. n − 1` for target `−nums[i]`; every pair that completes a triple with `i` stays inside `[lo, hi]`, and skipping equal values for `i` and after each recorded triple makes each value triple appear exactly once.

**Common wrong turn here:** skipping duplicates of `nums[i]` by comparing with `nums[i + 1]` instead of `nums[i − 1]`, which skips a value before using it and loses triples like `[-1, -1, 2]`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort `nums`.
2. For each `i`: if `nums[i] > 0`, stop (three positives cannot sum to 0); if `i > 0` and `nums[i] == nums[i − 1]`, skip.
3. `lo, hi = i + 1, n − 1`; while `lo < hi`: if the sum is 0, record, then move `lo` past equal values and `hi` past equal values; if smaller, `lo += 1`; else `hi -= 1`.
4. Return the recorded triples.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [-1, 0, 1, 2, -1, -4]` | `[[-1, -1, 2], [-1, 0, 1]]` | duplicates in input, unique triples out |
| `nums = [0, 1, 1]` | `[]` | no triple |
| `nums = [0, 0, 0]` | `[[0, 0, 0]]` | three equal values |
| `nums = [0, 0, 0, 0]` | `[[0, 0, 0]]` | the same triple must not repeat |
| `nums = [-2, 0, 1, 1, 2]` | `[[-2, 0, 2], [-2, 1, 1]]` | two triples for one fixed value |

**Common wrong turn here:** forgetting to move both pointers after recording a triple, which loops forever.

## If you got stuck
- **At step 3:** a comprehension gap. Decide what "distinct" means: distinct value triples, not distinct positions. Write the first example's answer by hand.
- **At step 5:** the real algorithmic difficulty. Fix one value and the rest is Two Sum II on a sorted array; that reduction is the whole idea.
- **At step 7:** an implementation problem. Duplicate skipping in three places (outer index, `lo` after a hit, `hi` after a hit) is where bugs live; test `[0, 0, 0, 0]` and `[-1, -1, 2]`.
