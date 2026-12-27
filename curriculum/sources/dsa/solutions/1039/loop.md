# 1039. Minimum Score Triangulation of Polygon: model 7-step loop

[LeetCode 1039](https://leetcode.com/problems/minimum-score-triangulation-of-polygon/) · Day 43 · Tools allowed: Days 1 to 43 (interval DP, Day 43).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 3 ≤ n ≤ 50 vertices with values 1 to 100 [Likely].
- Triangulations grow like Catalan numbers; interval DP is O(n^3) = 1.25·10^5 [Certain].

**Common wrong turn here:** greedily cutting the triangle with the smallest product first.

## 2. Contract
- **Input:** `values` of a convex polygon in order.
- **Output:** the minimum total, over all triangulations, of the product of each triangle's three vertex values [Certain].
- **Edge cases the output must handle:**
  - a triangle (one product);
  - equal values;
  - a small value worth reusing in many triangles.

**Common wrong turn here:** summing vertex values instead of products.

## 3. Brute force
`best(i, j)` = minimum over k in (i, j) of best(i, k) + best(k, j) + v[i]·v[k]·v[j], by plain recursion. Time exponential (Catalan), space O(n) [Certain].

**Common wrong turn here:** splitting the polygon on a vertex instead of an edge.

## 4. Target complexity
O(n^3) time, O(n^2) space [Certain].

**Common wrong turn here:** enumerating triangulations.

## 5. Redundancy
> The recursion solves the same sub-polygon (i, j) many times, though its best triangulation depends only on its two end vertices, and the edge (i, j) belongs to exactly one triangle (i, k, j), which splits it into two smaller sub-polygons.

**Common wrong turn here:** "branches repeat" without the fixed-edge split.

## 6. Tool and invariant
> `dp[i][j]` = best score for the polygon i..j (0 when j − i < 2); `dp[i][j] = min over k of dp[i][k] + dp[k][j] + v[i]·v[k]·v[j]`, filled by increasing length.

**Common wrong turn here:** filling by i ascending without regard to length.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dp` n × n of zeros.
2. For length 3..n, for each i, j = i + length − 1, take the min over k.
3. Return dp[0][n − 1].

| Input | Expected | What it catches |
|---|---|---|
| `values = [1, 2, 3]` | `6` | a triangle |
| `values = [3, 7, 4, 5]` | `144` | the ordinary case |
| `values = [1, 3, 1, 4, 1, 5]` | `13` | reuse small vertices |
| `values = [5, 5, 5]` | `125` | equal values |
| `values = [2, 1, 2, 1]` | `4` | choice of diagonal matters |

**Common wrong turn here:** no test where the diagonal choice matters.

## If you got stuck
- **At step 3:** a comprehension gap. Compare the two triangulations of [3, 7, 4, 5].
- **At step 5:** the real algorithmic difficulty. Which triangle must contain the edge (0, n − 1)?
- **At step 7:** an implementation problem. Fill by increasing length.
