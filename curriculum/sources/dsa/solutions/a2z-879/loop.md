# Check if there exists a subsequence with sum K: model 7-step loop

[Check if there exists a subsequence with sum K (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/check-if-there-exists-a-subsequence-with-sum-k?category=subsequence-pattern-problems&source=strivers-a2z-dsa-sheet) · Day 19, optional · Tools allowed: Days 1 to 19 (backtracking, Day 19); the DP version is taught on Day 31

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: nums are positive integers; return True if some non-empty subsequence sums to k; signature `checkSubsequenceSum(self, nums, k)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 20 for backtracking; values 1 to 100 [Unclear].
- Take-or-skip recursion is O(2^n); a reachable-sum DP is O(n · k) [Certain].

**Common wrong turn here:** greedily taking the largest values.

## 2. Contract
- **Input:** `nums`, k.
- **Output:** `True` if a subsequence sums to k [Certain].
- **Edge cases the output must handle:**
  - k equals one element;
  - k equals the total;
  - no subsequence works.

**Common wrong turn here:** requiring contiguous elements.

## 3. Brute force
Enumerate all 2^n subsets. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** counting the empty subset when k = 0 (k ≥ 1 here).

## 4. Target complexity
O(2^n) with pruning, or O(n · k) with DP [Certain].

**Common wrong turn here:** nothing faster in general (subset sum is NP-hard in n).

## 5. Redundancy
> Enumerating subsets from scratch rebuilds their sums, though the take-or-skip recursion carries the running sum and can stop a branch as soon as it exceeds k (values are positive).

**Common wrong turn here:** not naming the pruning on positive values.

## 6. Tool and invariant
> go(i, s) decides elements i.. with current sum s; return True at s == k; prune when s > k or i == n.

**Common wrong turn here:** pruning before checking s == k.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. go(0, 0).
2. Check s == k, prune s > k.
3. Try take, then skip.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3, 4, 5], k = 8` | `True` | the ordinary case |
| `nums = [4, 3, 9, 2], k = 10` | `False` | impossible |
| `nums = [7], k = 7` | `True` | one element |
| `nums = [1, 1, 1], k = 3` | `True` | total |

**Common wrong turn here:** no impossible test.

## If you got stuck
- **At step 3:** a comprehension gap. Find a subsequence summing to 8 in the first test.
- **At step 5:** the real algorithmic difficulty. Why can you stop when the sum passes k?
- **At step 7:** an implementation problem. Check equality before pruning.
