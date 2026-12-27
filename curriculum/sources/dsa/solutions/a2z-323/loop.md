# Subset sum equals to target: model 7-step loop

[Subset Sum Problem (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/subset-sum-problem-1611555638/1) · Day 31, optional · Tools allowed: Days 1 to 31 (grid DP and knapsack, Day 31)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `isSubsetSum(self, arr, target)` with positive values and target ≥ 1 [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 200, values and target up to 10^4 [Unclear].
- O(n · target) DP, or a bitset [Certain].

**Common wrong turn here:** greedily taking the largest values that fit.

## 2. Contract
- **Input:** `arr`, target.
- **Output:** `True` if some subset sums to target [Certain].
- **Edge cases the output must handle:**
  - target equals one element;
  - target equals the total;
  - target larger than the total.

**Common wrong turn here:** counting the empty subset for target 0 (target ≥ 1 here).

## 3. Brute force
Try all 2^n subsets. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** stopping at the first subset that exceeds the target (later ones may not).

## 4. Target complexity
O(n · target) [Certain].

**Common wrong turn here:** nothing polynomial in n alone (subset sum is NP-complete).

## 5. Redundancy
> Subsets with equal sums behave the same for the remaining elements, so tracking which sums are reachable replaces the enumeration.

**Common wrong turn here:** not naming reachable sums.

## 6. Tool and invariant
> ok[s] = True iff some subset of the processed elements sums to s; updating s downward uses each element once.

**Common wrong turn here:** iterating s upward (reuses elements).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. ok = [True] + [False] · target.
2. For each x, for s from target down to x: ok[s] |= ok[s − x].
3. Return ok[target].

| Input | Expected | What it catches |
|---|---|---|
| `arr = [3, 34, 4, 12, 5, 2], target = 9` | `True` | the ordinary case |
| `arr = [3, 34, 4, 12, 5, 2], target = 30` | `False` | impossible |
| `arr = [1], target = 1` | `True` | one element |
| `arr = [2, 4], target = 5` | `False` | parity |

**Common wrong turn here:** no impossible test.

## If you got stuck
- **At step 3:** a comprehension gap. Which sums are reachable after the first three elements?
- **At step 5:** the real algorithmic difficulty. What makes two subsets interchangeable?
- **At step 7:** an implementation problem. Iterate sums downward.
