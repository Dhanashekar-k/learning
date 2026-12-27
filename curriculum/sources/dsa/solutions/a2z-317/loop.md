# Count partitions with given difference: model 7-step loop

[Partitions with Given Difference (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/partitions-with-given-difference/1) · Day 31, optional · Tools allowed: Days 1 to 31 (grid DP and knapsack, Day 31)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: count the subsets S1 (by index, the rest is S2) with sum(S1) − sum(S2) = d, values non-negative, modulo 10^9 + 7; signature `countPartitions(self, arr, d)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 500, values up to 50, 0 ≤ d ≤ total [Unclear].
- Reduces to counting subsets with sum (total + d)/2: O(n · total) [Certain].

**Common wrong turn here:** enumerating pairs of subsets.

## 2. Contract
- **Input:** `arr`, d.
- **Output:** the number of index subsets S1 with sum(S1) − sum(S2) = d [Certain].
- **Edge cases the output must handle:**
  - total + d odd (0);
  - d = 0 (each balanced split counted once per side choice);
  - zeros (double).

**Common wrong turn here:** counting each split once instead of once per choice of S1.

## 3. Brute force
Check every subset S1. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** testing |S1 − S2| = d (that counts both orientations).

## 4. Target complexity
O(n · total) [Certain].

**Common wrong turn here:** nothing much faster.

## 5. Redundancy
> Enumerating subsets ignores that the condition only depends on sum(S1), which must equal (total + d)/2, so counting subsets per sum answers it.

**Common wrong turn here:** not naming the target (total + d)/2.

## 6. Tool and invariant
> sum(S1) − (total − sum(S1)) = d ⇔ sum(S1) = (total + d)/2; ways[s] counts index subsets with sum s.

**Common wrong turn here:** forgetting to reject odd total + d.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If total + d is odd or d > total, return 0.
2. Count subsets with sum (total + d)/2 by the downward knapsack row.
3. Return the count mod 10^9 + 7.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [5, 2, 6, 4], d = 3` | `1` | the ordinary case |
| `arr = [1, 1, 1, 1], d = 0` | `6` | balanced splits |
| `arr = [1, 2, 3], d = 7` | `0` | impossible |
| `arr = [0, 1], d = 1` | `2` | zero doubles |

**Common wrong turn here:** no d = 0 test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the condition in terms of sum(S1).
- **At step 5:** the real algorithmic difficulty. Which subset-sum question remains?
- **At step 7:** an implementation problem. Check parity first.
