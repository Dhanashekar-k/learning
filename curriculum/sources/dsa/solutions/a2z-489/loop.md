# Fractional Knapsack: model 7-step loop

[Fractional Knapsack (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/fractional-knapsack-1587115620/1) · Day 32, optional · Tools allowed: Days 1 to 32 (greedy with an exchange argument, Day 32)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `fractionalKnapsack(self, val, wt, capacity)` returning a float; the page rounds to 6 decimals [Unclear]. The checker compares within 1e-6.

## 1. Constraints
- 1 ≤ n ≤ 10^5, values and weights up to 10^5 [Unclear].
- Sorting by value per weight, O(n log n) [Certain].

**Common wrong turn here:** 0/1 knapsack DP (fractions are allowed here).

## 2. Contract
- **Input:** `val`, `wt`, capacity.
- **Output:** the maximum value when items may be split [Certain].
- **Edge cases the output must handle:**
  - capacity 0;
  - everything fits;
  - the last item taken partly.

**Common wrong turn here:** taking items whole only.

## 3. Brute force
An optimal solution takes at most one item partly, so try every subset of whole items that fits plus the best single partial item from the rest. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** allowing two partial items (never needed).

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** O(n) with weighted median selection (rarely asked).

## 5. Redundancy
> Trying subsets ignores that value per unit weight fully orders the items: filling capacity from the highest ratio down can only be improved by swapping in a higher-ratio unit, which is impossible.

**Common wrong turn here:** not naming value per unit weight.

## 6. Tool and invariant
> Items are taken in descending ratio; every unit of capacity used holds the highest-ratio material still available.

**Common wrong turn here:** sorting by value instead of value / weight.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort items by val / wt descending.
2. Take whole items while they fit, then a fraction of the next.
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `val = [60, 100, 120], wt = [10, 20, 30], capacity = 50` | `240.0` | the ordinary case |
| `val = [60, 100], wt = [10, 20], capacity = 50` | `160.0` | everything fits |
| `val = [10], wt = [4], capacity = 2` | `5.0` | half an item |
| `val = [5], wt = [10], capacity = 0` | `0.0` | no capacity |

**Common wrong turn here:** no fraction test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute the ratios of the first test.
- **At step 5:** the real algorithmic difficulty. Which unit of weight is worth the most?
- **At step 7:** an implementation problem. Sort by ratio.
