# 198. House Robber: model 7-step loop

[LeetCode 198](https://leetcode.com/problems/house-robber/) · Day 29 · Tools allowed: Days 1 to 29 (1-D DP, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 100; 0 ≤ nums[i] ≤ 400 [Likely].
- Subsets without adjacent houses grow like Fibonacci numbers (about 1.6^100): too many. O(n) DP [Certain].

**Common wrong turn here:** taking every other house (all even or all odd indices), which fails on [2, 1, 1, 2].

## 2. Contract
- **Input:** `nums`, the money in each house along a street.
- **Output:** the largest sum over sets of houses with no two adjacent [Certain].
- **Edge cases the output must handle:**
  - one house;
  - two non-adjacent picks separated by two houses;
  - zeros.

**Common wrong turn here:** assuming the best set alternates strictly.

## 3. Brute force
`best(i) = max(best(i + 1), nums[i] + best(i + 2))` by plain recursion (skip house i, or rob it and skip its neighbour). Time O(φ^n), space O(n) [Certain].

**Common wrong turn here:** robbing house i and then considering house i + 1.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** a 2-D DP over (house, robbed-previous) that is correct but bigger than needed.

## 5. Redundancy
> The recursion re-solves the best total from house i onward many times, though that value depends only on i, so the two most recent answers are enough to compute the next.

**Common wrong turn here:** "choices branch" without fixing the subproblem as a suffix or prefix.

## 6. Tool and invariant
> After processing house i, `cur` is the best total using houses 0..i and `prev` the best using houses 0..i − 1; then `best(0..i+1) = max(cur, prev + nums[i + 1])`.

**Common wrong turn here:** storing "best including house i" only, then forgetting the option of skipping it.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `prev, cur = 0, 0`.
2. For each x: `prev, cur = cur, max(cur, prev + x)`.
3. Return `cur`.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [1, 2, 3, 1]` | `4` | the ordinary case |
| `nums = [2, 7, 9, 3, 1]` | `12` | three picks |
| `nums = [5]` | `5` | one house |
| `nums = [2, 1, 1, 2]` | `4` | not strictly alternating |
| `nums = [0, 0, 0]` | `0` | zeros |

**Common wrong turn here:** no test that breaks the even/odd idea.

## If you got stuck
- **At step 3:** a comprehension gap. Work out [2, 1, 1, 2] by hand.
- **At step 5:** the real algorithmic difficulty here is small: either house i is robbed or it is not.
- **At step 7:** an implementation problem. Simultaneous assignment of prev and cur.
