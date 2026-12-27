# 1035. Uncrossed Lines: model 7-step loop

[LeetCode 1035](https://leetcode.com/problems/uncrossed-lines/) · Test 5, cold · Best tool: longest common subsequence DP (Day 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(nums1), len(nums2) ≤ 500; values 1 to 2000 [Likely].
- O(m·n) = 2.5·10^5 [Certain].

**Common wrong turn here:** greedily drawing the first available line for each element.

## 2. Contract
- **Input:** `nums1`, `nums2`, written on two parallel lines.
- **Output:** the most lines connecting equal values with no two lines crossing or sharing an endpoint [Certain].
- **Edge cases the output must handle:**
  - no common value (0);
  - one element each;
  - repeated values.

**Common wrong turn here:** allowing a number to be used by two lines.

## 3. Brute force
`lines(i, j)`: if the elements match, `1 + lines(i + 1, j + 1)`, else the max of skipping either. Plain recursion. Time O(2^(m+n)), space O(m + n) [Certain].

**Common wrong turn here:** in the match case, assuming a different partner could be better (it cannot, by an exchange argument).

## 4. Target complexity
O(m·n) time, O(n) space [Certain].

**Common wrong turn here:** a graph matching algorithm.

## 5. Redundancy
> Non-crossing lines between equal values are exactly a common subsequence of the two arrays, and the recursion re-solves the same pair of suffixes many times, so the LCS table with one cell per pair answers it.

**Common wrong turn here:** missing the reduction to LCS.

## 6. Tool and invariant
> `dp[i][j]` = most lines using `nums1[:i]` and `nums2[:j]`: `dp[i−1][j−1] + 1` when the last values are equal, else `max(dp[i−1][j], dp[i][j−1])`.

**Common wrong turn here:** the rolling row losing its diagonal value.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `prev = [0] · (n + 1)`.
2. For each a in nums1, build `cur` from prev and cur.
3. Return `prev[n]`.

| Input | Expected | What it catches |
|---|---|---|
| `nums1 = [1, 4, 2], nums2 = [1, 2, 4]` | `2` | crossing lines are not allowed |
| `nums1 = [2, 5, 1, 2, 5], nums2 = [10, 5, 2, 1, 5, 2]` | `3` | the ordinary case |
| `nums1 = [1, 3, 7, 1, 7, 5], nums2 = [1, 9, 2, 5, 1]` | `2` | repeated values |
| `nums1 = [1], nums2 = [2]` | `0` | nothing common |
| `nums1 = [1], nums2 = [1]` | `1` | one line |

**Common wrong turn here:** no test where two possible lines cross.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the lines for the first test; why not three?
- **At step 5:** the real algorithmic difficulty. Non-crossing means the matched values appear in the same order in both arrays.
- **At step 7:** an implementation problem. It is LCS code with lists instead of strings.
