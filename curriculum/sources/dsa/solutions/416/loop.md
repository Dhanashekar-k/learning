# 416. Partition Equal Subset Sum: model 7-step loop

[LeetCode 416](https://leetcode.com/problems/partition-equal-subset-sum/) · Day 31 · Tools allowed: Days 1 to 31 (0/1 knapsack, Day 31).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 200; 1 ≤ nums[i] ≤ 100, so the total is at most 2·10^4 and the target at most 10^4 [Likely].
- 2^200 subsets is impossible; the knapsack table is O(n · target) = 2·10^6 [Certain].

**Common wrong turn here:** sorting and greedily filling one side, which fails on [3, 3, 2, 2, 2].

## 2. Contract
- **Input:** `nums` of positive integers.
- **Output:** `True` if the array can be split into two subsets with equal sums [Certain].
- **Edge cases the output must handle:**
  - an odd total (impossible);
  - one element;
  - an element larger than half the total.

**Common wrong turn here:** forgetting the odd-total check, which makes target a non-integer.

## 3. Brute force
Try every subset and check whether it sums to half the total. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** trying only contiguous splits.

## 4. Target complexity
O(n · target) time, O(target) space [Certain].

**Common wrong turn here:** a 2-D table when one row, iterated downward, suffices.

## 5. Redundancy
> Enumerating subsets reaches the same partial sum through many different subsets, though only which sums are reachable matters, so one boolean per sum up to the target suffices.

**Common wrong turn here:** "subsets are many" without naming the reachable sum as the state.

## 6. Tool and invariant
> `can[s]` is true when some subset of the elements processed so far sums to s; for each x, update s from target down to x with `can[s] |= can[s − x]`, so each element is used at most once.

**Common wrong turn here:** iterating s upward, which lets one element be used repeatedly.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If the total is odd, return False; `target = total // 2`.
2. `can = [True] + [False] · target`; for each x, for s from target down to x: `can[s] |= can[s − x]`.
3. Return `can[target]`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 5, 11, 5]` | `True` | the ordinary case |
| `nums = [1, 2, 3, 5]` | `False` | odd total |
| `nums = [1]` | `False` | one element |
| `nums = [2, 2]` | `True` | two equal elements |
| `nums = [3, 3, 2, 2, 2]` | `True` | greedy fails |
| `nums = [1, 2, 5]` | `False` | even total, no split |

**Common wrong turn here:** testing only odd totals for the False case.

## If you got stuck
- **At step 3:** a comprehension gap. Find the split in [3, 3, 2, 2, 2].
- **At step 5:** the real algorithmic difficulty. Reduce to "is there a subset summing to total / 2?", then track reachable sums.
- **At step 7:** an implementation problem. Iterate sums downward.
