# Subsets I: model 7-step loop

[Subset Sums (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/subset-sums2234/1) · Day 19, optional · Tools allowed: Days 1 to 19 (backtracking, Day 19)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return the sums of all 2^n subsets (including the empty one, sum 0) in ascending order; signature `subsetSums(self, arr)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 15; values up to 10^4 [Unclear].
- 2^n sums must be produced [Certain].

**Common wrong turn here:** returning only distinct sums.

## 2. Contract
- **Input:** `arr`.
- **Output:** all 2^n subset sums, sorted ascending [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - duplicates (sums repeat);
  - zeros.

**Common wrong turn here:** omitting the empty subset.

## 3. Brute force
For each mask, sum its elements. Time O(2^n · n), space O(2^n) [Certain].

**Common wrong turn here:** masks to 2^n inclusive.

## 4. Target complexity
O(2^n) plus sorting O(2^n · n) [Certain].

**Common wrong turn here:** trying to beat the output size.

## 5. Redundancy
> Summing each mask from scratch re-adds shared elements, though the take-or-skip recursion carries the running sum so each sum costs O(1).

**Common wrong turn here:** not naming the running sum.

## 6. Tool and invariant
> go(i, s): at i == n record s; otherwise recurse with s (skip) and s + arr[i] (take).

**Common wrong turn here:** recording at every level, which creates extra sums.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. go(0, 0).
2. Record at the leaves.
3. Sort the result.

| Input | Expected | What it catches |
|---|---|---|
| `arr = [2, 3]` | `[0, 2, 3, 5]` | the ordinary case |
| `arr = [5, 2, 1]` | `[0, 1, 2, 3, 5, 6, 7, 8]` | three elements |
| `arr = [1]` | `[0, 1]` | one element |
| `arr = [1, 1]` | `[0, 1, 1, 2]` | duplicates |

**Common wrong turn here:** no duplicates test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the take/skip tree for [2, 3].
- **At step 5:** the real algorithmic difficulty. What does a leaf of the tree represent?
- **At step 7:** an implementation problem. Sort at the end.
