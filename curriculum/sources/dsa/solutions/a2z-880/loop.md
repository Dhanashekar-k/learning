# Count all subsequences with sum K: model 7-step loop

[Count all subsequences with sum K (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/count-all-subsequences-with-sum-k?category=subsequence-pattern-problems&source=strivers-a2z-dsa-sheet) · Day 19, optional · Tools allowed: Days 1 to 19 (backtracking, Day 19); the counting DP is taught on Day 31

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: nums are positive; count the non-empty subsequences (by index sets) summing to k; signature `countSubsequenceWithTargetSum(self, nums, k)` [Unclear]. The site may ask for the count modulo 10^9 + 7.

## 1. Constraints
- 1 ≤ n ≤ 20 for backtracking; values 1 to 100 [Unclear].
- O(2^n) by recursion, O(n · k) by DP [Certain].

**Common wrong turn here:** counting distinct value sets instead of index sets.

## 2. Contract
- **Input:** `nums`, k.
- **Output:** the number of index subsets with sum k [Certain].
- **Edge cases the output must handle:**
  - duplicates (each index set counts);
  - no subsequence (0);
  - k equals the total.

**Common wrong turn here:** deduplicating equal values.

## 3. Brute force
Enumerate all 2^n subsets. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** including the empty subset.

## 4. Target complexity
O(n · k) [Certain].

**Common wrong turn here:** nothing faster in general.

## 5. Redundancy
> Enumerating subsets ignores that many share the same running sum after the same prefix, so counting ways per (prefix, sum) collapses them.

**Common wrong turn here:** not naming the (prefix, sum) state.

## 6. Tool and invariant
> ways[s] = number of index subsets of the processed prefix with sum s; processing x adds ways[s − x] into ways[s], iterating s downward so x is used at most once.

**Common wrong turn here:** iterating s upward, which reuses x.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. ways = [1] + [0] · k.
2. For each x, for s from k down to x: ways[s] += ways[s − x].
3. Return ways[k].

| Input | Expected | What it catches |
|---|---|---|
| `nums = [4, 9, 2, 5, 1], k = 10` | `2` | the ordinary case |
| `nums = [4, 2, 10, 5, 1, 3], k = 5` | `3` | several ways |
| `nums = [1, 1, 1], k = 2` | `3` | duplicates by index |
| `nums = [5], k = 3` | `0` | none |

**Common wrong turn here:** no duplicates test.

## If you got stuck
- **At step 3:** a comprehension gap. List the subsequences of the first test that sum to 10.
- **At step 5:** the real algorithmic difficulty. Which subproblems repeat?
- **At step 7:** an implementation problem. Iterate sums downward.
