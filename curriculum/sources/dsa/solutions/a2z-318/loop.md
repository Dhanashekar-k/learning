# Count subsets with sum K: model 7-step loop

[Perfect Sum Problem (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/perfect-sum-problem5633/1) · Day 31, optional · Tools allowed: Days 1 to 31 (grid DP and knapsack, Day 31)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: non-negative values (zeros allowed); count the subsets (by index) with sum target, modulo 10^9 + 7; signature `perfectSum(self, arr, target)` [Unclear]. Newer versions of the page may drop the modulus.

## 1. Constraints
- 1 ≤ n ≤ 10^3, values and target up to 10^3 [Unclear].
- O(n · target) = 10^6 [Certain].

**Common wrong turn here:** skipping zeros (each zero doubles the count).

## 2. Contract
- **Input:** `arr`, target.
- **Output:** the number of index subsets with sum target, mod 10^9 + 7 [Certain].
- **Edge cases the output must handle:**
  - zeros in the array;
  - target 0 (empty subset counts);
  - no subset.

**Common wrong turn here:** iterating the sum loop only down to 1, which skips the update for x = 0.

## 3. Brute force
Count over all 2^n subsets. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** excluding the empty subset when target = 0.

## 4. Target complexity
O(n · target) [Certain].

**Common wrong turn here:** nothing much faster.

## 5. Redundancy
> Subsets with the same sum after the same prefix extend identically, so counting ways per sum replaces enumerating them.

**Common wrong turn here:** not naming ways per sum.

## 6. Tool and invariant
> ways[s] = number of index subsets of the processed prefix summing to s; for x, iterate s downward from target to x and add ways[s − x] (for x = 0 this doubles every entry).

**Common wrong turn here:** iterating upward, which reuses x.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. ways = [1] + [0] · target.
2. For each x, for s from target down to x: ways[s] = (ways[s] + ways[s − x]) mod p.
3. Return ways[target].

| Input | Expected | What it catches |
|---|---|---|
| `arr = [2, 3, 5, 6, 8, 10], target = 10` | `3` | the ordinary case |
| `arr = [1, 2, 3, 4, 5], target = 10` | `3` | several sizes |
| `arr = [0, 0, 1], target = 1` | `4` | zeros double |
| `arr = [5], target = 3` | `0` | none |

**Common wrong turn here:** no zeros test.

## If you got stuck
- **At step 3:** a comprehension gap. List the subsets of the third test.
- **At step 5:** the real algorithmic difficulty. What do zeros do to every count?
- **At step 7:** an implementation problem. Iterate sums downward, including s = x.
