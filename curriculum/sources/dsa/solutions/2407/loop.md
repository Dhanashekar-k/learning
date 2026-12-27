# 2407. Longest Increasing Subsequence II: model 7-step loop

[LeetCode 2407](https://leetcode.com/problems/longest-increasing-subsequence-ii/) · Day 41 · Tools allowed: Days 1 to 41 (segment tree for range max over values, Day 41).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; 1 ≤ nums[i], k ≤ 10^5 [Likely].
- The O(n^2) DP is 5·10^9: too slow. A max segment tree over values is O(n log V) [Certain].

**Common wrong turn here:** the patience-sorting LIS, which cannot enforce the "difference at most k" rule.

## 2. Contract
- **Input:** `nums`, k.
- **Output:** the length of the longest strictly increasing subsequence whose adjacent elements differ by at most k [Certain].
- **Edge cases the output must handle:**
  - repeated values (not strictly increasing);
  - a gap larger than k breaking a chain;
  - one element.

**Common wrong turn here:** allowing a difference of 0.

## 3. Brute force
`dp[i] = 1 + max dp[j]` over j < i with `0 < nums[i] − nums[j] ≤ k`. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** comparing against values ≥ nums[i] − k inclusive of nums[i] itself.

## 4. Target complexity
O(n log V) [Certain].

**Common wrong turn here:** a Fenwick tree for prefix max, which cannot restrict to the window [v − k, v − 1].

## 5. Redundancy
> For each element the brute force scans all earlier ones, though only the best length ending at each value matters, and the candidates are exactly the values in [v − k, v − 1], a contiguous range that a max segment tree over values answers in O(log V).

**Common wrong turn here:** "scans repeat" without indexing the DP by value.

## 6. Tool and invariant
> `best[v]` = longest valid subsequence so far ending with value v, stored in a max segment tree; for each x: `cur = 1 + max(best[x − k .. x − 1])`, then set `best[x] = max(best[x], cur)`.

**Common wrong turn here:** including x itself in the query range.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Iterative max segment tree of size V = max(nums) + 1.
2. For each x: query [max(1, x − k), x − 1], update position x.
3. Return the overall max.

| Input | Expected | What it catches |
|---|---|---|
| `nums = [4, 2, 1, 4, 3, 4, 5, 8, 15], k = 3` | `5` | the ordinary case |
| `nums = [7, 4, 5, 1, 8, 12, 4, 7], k = 5` | `4` | several chains |
| `nums = [1, 5], k = 1` | `1` | gap too large |
| `nums = [1], k = 1` | `1` | one element |
| `nums = [1, 2, 3, 4], k = 1` | `4` | tight steps |
| `nums = [2, 2, 2], k = 5` | `1` | repeats do not count |

**Common wrong turn here:** no repeated-value test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the length-5 subsequence in the first test.
- **At step 5:** the real algorithmic difficulty. Index the DP by value; the window of allowed predecessors is a range.
- **At step 7:** an implementation problem. Query strictly below x; clamp the left end at 1.
