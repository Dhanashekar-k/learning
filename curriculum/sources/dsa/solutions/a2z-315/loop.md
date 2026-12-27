# 0 and 1 Knapsack: model 7-step loop

[0 - 1 Knapsack Problem (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/0-1-knapsack-problem0945/1) · Day 31, optional · Tools allowed: Days 1 to 31 (grid DP and knapsack, Day 31)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `knapsack(self, W, val, wt)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 1000, W ≤ 1000, weights and values up to 1000 [Unclear].
- O(n · W) = 10^6 [Certain].

**Common wrong turn here:** greedy by value per weight (that solves the fractional version only).

## 2. Contract
- **Input:** W, `val`, `wt`.
- **Output:** the maximum total value with total weight ≤ W [Certain].
- **Edge cases the output must handle:**
  - no item fits (0);
  - everything fits;
  - ratio-greedy trap.

**Common wrong turn here:** allowing an item twice.

## 3. Brute force
Try all 2^n subsets. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** checking weight after summing value (fine) or not at all (wrong).

## 4. Target complexity
O(n · W) [Certain].

**Common wrong turn here:** nothing polynomial in n alone (NP-hard in general).

## 5. Redundancy
> Subsets with the same weight differ only in value, so for each capacity only the best value matters, which a row indexed by capacity stores.

**Common wrong turn here:** not naming best value per capacity.

## 6. Tool and invariant
> best[c] = maximum value of a subset of processed items with weight ≤ c; iterating c downward uses each item once.

**Common wrong turn here:** iterating c upward (that is unbounded knapsack).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. best = [0] · (W + 1).
2. For each item, for c from W down to wt: best[c] = max(best[c], best[c − wt] + val).
3. Return best[W].

| Input | Expected | What it catches |
|---|---|---|
| `W = 4, val = [1, 2, 3], wt = [4, 5, 1]` | `3` | the ordinary case |
| `W = 3, val = [1, 2, 3], wt = [4, 5, 6]` | `0` | nothing fits |
| `W = 5, val = [10, 40, 30, 50], wt = [5, 4, 6, 3]` | `50` | one item best |
| `W = 10, val = [5, 4, 3], wt = [1, 2, 3]` | `12` | everything fits |

**Common wrong turn here:** no nothing-fits test.

## If you got stuck
- **At step 3:** a comprehension gap. Try greedy by ratio on a small case and find a counterexample.
- **At step 5:** the real algorithmic difficulty. What makes two subsets of the same weight comparable?
- **At step 7:** an implementation problem. Iterate capacities downward.
