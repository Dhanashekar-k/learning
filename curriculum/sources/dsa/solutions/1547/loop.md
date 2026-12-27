# 1547. Minimum Cost to Cut a Stick: model 7-step loop

[LeetCode 1547](https://leetcode.com/problems/minimum-cost-to-cut-a-stick/) · Day 43 · Tools allowed: Days 1 to 43 (interval DP over cut positions, Day 43).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 10^6 (stick length); 1 ≤ cuts ≤ min(n − 1, 100), distinct positions [Likely].
- The DP must run over cut indices, not positions: O(m^3) with m = cuts + 2 ≈ 10^6 steps [Certain].

**Common wrong turn here:** a DP over stick positions 0..n, which is 10^12 states.

## 2. Contract
- **Input:** n and `cuts`.
- **Output:** the minimum total cost, where each cut costs the length of the piece being cut [Certain].
- **Edge cases the output must handle:**
  - one cut (cost n);
  - cuts given unsorted;
  - evenly spaced cuts.

**Common wrong turn here:** assuming cuts are sorted.

## 3. Brute force
Try every order of cuts recursively, tracking the pieces. Time O(m! · m), space O(m) [Certain].

**Common wrong turn here:** charging the length of the smaller piece.

## 4. Target complexity
O(m^3) time, O(m^2) space [Certain].

**Common wrong turn here:** greedy "cut nearest the middle first".

## 5. Redundancy
> Every order of cuts on a segment between two existing cuts leads to the same subproblems once the first cut inside it is chosen, so the cost depends only on the segment's two endpoint cuts.

**Common wrong turn here:** "orders are many" without naming the segment between two cut positions as the state.

## 6. Tool and invariant
> With sorted positions p = [0] + cuts + [n], `dp[i][j]` = cheapest way to make all cuts strictly between p[i] and p[j]; `dp[i][j] = (p[j] − p[i]) + min over k in (i, j) of dp[i][k] + dp[k][j]`, 0 when j = i + 1.

**Common wrong turn here:** adding the segment length when there is no cut inside.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort cuts; build p.
2. Fill dp by increasing gap.
3. Return dp[0][m − 1].

| Input | Expected | What it catches |
|---|---|---|
| `n = 7, cuts = [1, 3, 4, 5]` | `16` | the ordinary case |
| `n = 9, cuts = [5, 6, 1, 4, 2]` | `22` | unsorted cuts |
| `n = 2, cuts = [1]` | `2` | one cut |
| `n = 10, cuts = [5]` | `10` | one cut in the middle |
| `n = 5, cuts = [1, 2, 3, 4]` | `12` | evenly spaced |

**Common wrong turn here:** no unsorted input.

## If you got stuck
- **At step 3:** a comprehension gap. Try two different orders for the first test.
- **At step 5:** the real algorithmic difficulty. Index the DP by cuts, not by positions.
- **At step 7:** an implementation problem. Sort, add both ends, fill by gap.
