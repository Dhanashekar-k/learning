# Matrix chain multiplication: model 7-step loop

[Matrix chain multiplication](https://www.geeksforgeeks.org/problems/matrix-chain-multiplication0303/1) (GeeksforGeeks, Striver A2Z item) · Day 49 (coverage) · Tools allowed: Days 1 to 49 (interval DP, Day 43).

The input format and limits here are from memory of the GeeksforGeeks page [Unclear]: an array `arr` of n ≥ 2 dimensions, where matrix i (1-based) is arr[i − 1] × arr[i], with n up to about 100 and dimensions up to about 500. The method name `matrixMultiplication(arr)` is chosen here [Unclear].

## 1. Constraints
- n − 1 matrices, n up to about 100 [Unclear].
- The number of parenthesisations is a Catalan number (exponential); interval DP is O(n^3) = 10^6 [Certain].

**Common wrong turn here:** greedily multiplying the cheapest adjacent pair first.

## 2. Contract
- **Input:** `arr`, the dimension list.
- **Output:** the minimum number of scalar multiplications to compute the whole product [Certain].
- **Edge cases the output must handle:**
  - two dimensions (one matrix, cost 0);
  - three dimensions (one product);
  - very unbalanced dimensions.

**Common wrong turn here:** treating arr as n matrices instead of n − 1.

## 3. Brute force
Try every top-level split k and recurse on both sides, without memoisation. Time exponential (Catalan), space O(n) [Certain].

**Common wrong turn here:** the wrong merge cost: it is arr[i − 1] · arr[k] · arr[j].

## 4. Target complexity
O(n^3) [Certain].

**Common wrong turn here:** O(n^2) DP over prefixes, which loses the inner structure.

## 5. Redundancy
> The recursion recomputes the cost of the same sub-chains many times, though the best cost of chain i..j depends only on (i, j), so an n × n table filled by increasing chain length solves each once.

**Common wrong turn here:** "subproblems repeat" without the interval state.

## 6. Tool and invariant
> `dp[i][j]` = cheapest way to multiply matrices i..j; `dp[i][i] = 0`; `dp[i][j] = min over k in i..j−1 of dp[i][k] + dp[k+1][j] + arr[i−1] · arr[k] · arr[j]`, filled by increasing j − i.

**Common wrong turn here:** filling row by row, before shorter intervals are ready.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. m = n − 1 matrices; dp m × m of zeros.
2. For length 2..m, every (i, j), try every k.
3. Return dp[1][m] (1-based) or dp[0][m − 1].

| Input | Expected | What it catches |
|---|---|---|
| `arr = [2, 1, 3, 4]` | `20` | the ordinary case |
| `arr = [1, 2, 3, 4, 3]` | `30` | four matrices |
| `arr = [3, 4]` | `0` | one matrix |
| `arr = [10, 20, 30]` | `6000` | one product |
| `arr = [40, 20, 30, 10, 30]` | `26000` | unbalanced dimensions |

**Common wrong turn here:** no single-matrix test.

## If you got stuck
- **At step 3:** a comprehension gap. Cost both orders of [2, 1, 3, 4] by hand.
- **At step 5:** the real algorithmic difficulty. What two indices describe every subproblem?
- **At step 7:** an implementation problem. Fill by increasing interval length.
