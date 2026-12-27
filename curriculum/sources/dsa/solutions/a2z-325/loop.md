# Unbounded knapsack: model 7-step loop

[Unbounded knapsack (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/unbounded-knapsack?category=dp-on-subsequences&source=strivers-a2z-dsa-sheet) · Day 31, optional · Tools allowed: Days 1 to 31 (grid DP and knapsack, Day 31)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `unboundedKnapsack(self, wt, val, W)`; each item may be taken any number of times [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 1000, W ≤ 1000 [Unclear].
- O(n · W) [Certain].

**Common wrong turn here:** taking only the best-ratio item (remaining capacity may be wasted).

## 2. Contract
- **Input:** `wt`, `val`, W.
- **Output:** the maximum total value with total weight ≤ W [Certain].
- **Edge cases the output must handle:**
  - no item fits (0);
  - one item repeated;
  - ratio trap.

**Common wrong turn here:** limiting each item to one copy.

## 3. Brute force
Recursion: take another copy of item i or move to item i + 1. Time exponential, space O(n + W) [Certain].

**Common wrong turn here:** moving to i + 1 after taking (that is 0/1).

## 4. Target complexity
O(n · W) [Certain].

**Common wrong turn here:** nothing much faster.

## 5. Redundancy
> The recursion recomputes the best value for the same remaining capacity many times, though that value does not depend on how the capacity was used.

**Common wrong turn here:** not naming best value per capacity.

## 6. Tool and invariant
> best[c] = maximum value with weight ≤ c using unlimited copies; iterating c upward lets best[c − w] already include copies of the current item.

**Common wrong turn here:** iterating downward (that is 0/1).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. best = [0] · (W + 1).
2. For each item, for c from w up to W: best[c] = max(best[c], best[c − w] + v).
3. Return best[W].

| Input | Expected | What it catches |
|---|---|---|
| `wt = [2, 4, 6], val = [5, 11, 13], W = 10` | `27` | the ordinary case |
| `wt = [1, 3, 4, 5], val = [10, 40, 50, 70], W = 8` | `110` | mixed copies |
| `wt = [5], val = [10], W = 4` | `0` | nothing fits |
| `wt = [1], val = [1], W = 3` | `3` | one item repeated |

**Common wrong turn here:** no nothing-fits test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the best combination for the first test by hand.
- **At step 5:** the real algorithmic difficulty. Does the best for capacity c depend on the items used to reach it?
- **At step 7:** an implementation problem. Iterate capacities upward.
