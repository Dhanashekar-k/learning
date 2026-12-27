# 2226. Maximum Candies Allocated to K Children: model 7-step loop

[LeetCode 2226](https://leetcode.com/problems/maximum-candies-allocated-to-k-children/) · Test 2, cold · Best tool: binary search on the answer, taught on Day 11.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^5 piles, each up to 10^7 candies; k up to 10^12 [Likely].
- Trying every amount from 1 to 10^7 with an O(n) check is 10^12 operations; about 24 checks of O(n) are fine. The total can reach 10^12, so 32-bit sums overflow in other languages [Certain].

**Common wrong turn here:** assuming k ≤ n; k can be far larger than the number of piles.

## 2. Contract
- **Input:** `candies` (pile sizes) and `k` (children).
- **Output:** the largest x such that k children can each receive x candies, each child's share taken from a single pile (piles may be split, leftovers discarded); 0 if not even one candy each is possible [Certain].
- **Edge cases the output must handle:**
  - total candies fewer than k (answer 0);
  - one pile;
  - k = 1 (answer = largest pile);
  - very large k.

**Common wrong turn here:** answering `sum // k`, which ignores that a share cannot combine two piles.

## 3. Brute force
Try x from the largest pile down to 1; return the first x with `sum(c // x) ≥ k`, else 0. Time O(max · n), space O(1) [Certain].

**Common wrong turn here:** starting at x = 1 and stopping at the first failure without proving monotonicity.

## 4. Target complexity
O(n log(max pile)) [Certain].

**Common wrong turn here:** sorting piles and handing them out greedily, which does not decide the share size.

## 5. Redundancy
> The brute force checks every share size, though "k children can get x each" only becomes false as x grows, so one check at a middle value discards half the range.

**Common wrong turn here:** "the check is slow"; the number of checks is the waste.

## 6. Tool and invariant
> Binary search the largest x in `[1, max(candies)]` with `sum(c // x for c in candies) ≥ k`; the count is non-increasing in x, so the feasible values form a prefix and the search keeps `lo` feasible (or 0) and `hi + 1` infeasible.

**Common wrong turn here:** searching for the first true instead of the last true, an off-by-one in the direction.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `lo, hi = 0, max(candies)` (0 stands for "nothing possible").
2. While `lo < hi`: `mid = (lo + hi + 1) // 2`; if the count at mid `≥ k`, `lo = mid`, else `hi = mid − 1`.
3. Return `lo`.

| Input | Expected | What it catches |
|---|---|---|
| `candies = [5, 8, 6], k = 3` | `5` | the ordinary case |
| `candies = [2, 5], k = 11` | `0` | impossible |
| `candies = [1], k = 1` | `1` | smallest input |
| `candies = [10000000], k = 1` | `10000000` | answer at the upper bound |
| `candies = [4, 7, 5], k = 4` | `3` | a pile split two ways |
| `candies = [1, 1, 1], k = 1000000000000` | `0` | huge k |

**Common wrong turn here:** `mid = (lo + hi) // 2` with `lo = mid`, which loops forever when `hi = lo + 1`.

## If you got stuck
- **At step 3:** a comprehension gap. For the first example, check by hand whether 6 each is possible and whether 5 each is.
- **At step 5:** the real algorithmic difficulty. The question "what is the largest x" becomes "is x possible", which is easy and monotone.
- **At step 7:** an implementation problem. Search for the last true with an upper mid, and start `lo` at 0.
