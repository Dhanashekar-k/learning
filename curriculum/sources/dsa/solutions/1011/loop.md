# 1011. Capacity To Ship Packages Within D Days: model 7-step loop

[LeetCode 1011](https://leetcode.com/problems/capacity-to-ship-packages-within-d-days/) · Day 11, core · Tools allowed: Days 1 to 11 (binary search on the answer space).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 5·10^4 packages, each weighing 1 to 500; 1 ≤ days ≤ number of packages [Likely].
- The answer lies between max(weights) and sum(weights) ≤ 2.5·10^7; trying each is too slow, ~25 binary-search steps of O(n) are cheap [Certain].

**Common wrong turn here:** allowing packages to be reordered; they must ship in the given order.

## 2. Contract
- **Input:** `weights` in order and `days`.
- **Output:** the least ship capacity that ships all packages in order within `days`, each day loading a contiguous run without exceeding the capacity [Certain].
- **Edge cases the output must handle:**
  - days = 1 (capacity = total);
  - days = n (capacity = max weight);
  - one package;
  - a heavy package that forces its own day.

**Common wrong turn here:** starting the search at 1, which allows capacities below the heaviest package (that package could never ship).

## 3. Brute force
Try capacities from max(weights) upwards, simulating the greedy loading each time. Time O(sum·n), space O(1) [Certain].

**Common wrong turn here:** simulating with a non-greedy split (trying all splits), which is exponential.

## 4. Target complexity
O(n log(sum − max)) [Certain].

**Common wrong turn here:** dynamic programming over splits (O(n^2·days)); unnecessary.

## 5. Redundancy
> The brute force tests every capacity in order, though feasibility is monotone in the capacity, so one greedy simulation at a middle capacity rules out half the range.

**Common wrong turn here:** saying "the simulation is slow"; it is O(n) and needed, the number of tries is the waste.

## 6. Tool and invariant
> Binary search the first capacity in `[max(weights), sum(weights)]` whose greedy day count is at most `days`; loading each day as full as possible uses the fewest days for a fixed capacity, and that count only falls as capacity grows.

**Common wrong turn here:** counting days by starting a new day only after exceeding the capacity, and forgetting to place the current package on the new day.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `need(c)`: walk the weights, adding to the current day; when adding would exceed c, start a new day with this package; return the day count.
2. `lo, hi = max(weights), sum(weights)`; first c with `need(c) <= days`.
3. Return `lo`.

| Input | Expected | What it catches |
|---|---|---|
| `weights = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], days = 5` | `15` | the ordinary case |
| `weights = [3, 2, 2, 4, 1, 4], days = 3` | `6` | uneven split |
| `weights = [1, 2, 3, 1, 1], days = 4` | `3` | the heaviest package sets the floor |
| `weights = [10], days = 1` | `10` | one package |
| `weights = [1, 1, 1, 1], days = 4` | `1` | days = n |
| `weights = [5, 5, 5], days = 1` | `15` | days = 1 |

**Common wrong turn here:** `lo = 1` with no guard, which can return a capacity smaller than a package.

## If you got stuck
- **At step 3:** a comprehension gap. Split the first example into five days by hand at capacity 15.
- **At step 5:** the real algorithmic difficulty. Same shape as Koko: a monotone yes/no question over capacities, answered by a greedy simulation.
- **At step 7:** an implementation problem. The lower bound is the heaviest package, and the new day starts with the package that did not fit.
