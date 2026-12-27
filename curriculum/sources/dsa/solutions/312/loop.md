# 312. Burst Balloons: model 7-step loop

[LeetCode 312](https://leetcode.com/problems/burst-balloons/) · Day 43 · Tools allowed: Days 1 to 43 (interval DP on the last action, Day 43).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 300; 0 ≤ nums[i] ≤ 100 [Likely].
- n! burst orders is impossible; the interval DP is O(n^3) ≈ 4.5·10^6 inner steps [Certain].

**Common wrong turn here:** choosing which balloon to burst first, which leaves neighbours that keep changing.

## 2. Contract
- **Input:** `nums`. Bursting balloon i earns left · nums[i] · right, where left and right are its current neighbours (1 beyond the ends).
- **Output:** the maximum total coins from bursting all balloons [Certain].
- **Edge cases the output must handle:**
  - one balloon;
  - zeros (cheap to burst early);
  - all equal values.

**Common wrong turn here:** forgetting the virtual 1s at both ends.

## 3. Brute force
Try every burst order recursively on the remaining list. Time O(n! · n), space O(n) [Certain].

**Common wrong turn here:** memoising on the remaining list as a tuple, which still has exponentially many states.

## 4. Target complexity
O(n^3) time, O(n^2) space [Certain].

**Common wrong turn here:** greedy by smallest value.

## 5. Redundancy
> Choosing the first burst leaves two sides whose neighbours still interact, though choosing the last balloon k to burst in an open interval (i, j) fixes its neighbours as i and j and splits the problem into two independent intervals.

**Common wrong turn here:** missing the "last balloon" reversal.

## 6. Tool and invariant
> Pad with 1 at both ends; `dp[i][j]` = best coins from bursting every balloon strictly between i and j; `dp[i][j] = max over k in (i, j) of dp[i][k] + a[i]·a[k]·a[j] + dp[k][j]`, by increasing interval length.

**Common wrong turn here:** using closed intervals, which double count the boundaries.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `a = [1] + nums + [1]`, m = len(a).
2. For gap 2..m − 1, for each i, j = i + gap, take the max over k.
3. Return dp[0][m − 1].

| Input | Expected | What it catches |
|---|---|---|
| `nums = [3, 1, 5, 8]` | `167` | the ordinary case |
| `nums = [1, 5]` | `10` | two balloons |
| `nums = [7]` | `7` | one balloon |
| `nums = [1, 1, 1]` | `3` | equal values |
| `nums = [0, 9, 0]` | `9` | zeros |

**Common wrong turn here:** no single-balloon test.

## If you got stuck
- **At step 3:** a comprehension gap. Work out the best order for [3, 1, 5, 8].
- **At step 5:** the real algorithmic difficulty. Which balloon's neighbours are known for sure?
- **At step 7:** an implementation problem. Open intervals over the padded array.
