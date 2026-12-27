# 1578. Minimum Time to Make Rope Colorful: model 7-step loop

[LeetCode 1578](https://leetcode.com/problems/minimum-time-to-make-rope-colorful/) · Day 33 (greedy review) · Tools allowed: Days 1 to 33 (greedy, Day 32).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; colors lowercase; 1 ≤ neededTime[i] ≤ 10^4 [Likely].
- O(n) one pass [Certain].

**Common wrong turn here:** comparing each balloon only with its right neighbour and removing the cheaper of the pair, which miscounts runs of three or more.

## 2. Contract
- **Input:** `colors` and `neededTime` (the cost to remove each balloon).
- **Output:** the least total time to remove balloons so that no two adjacent remaining balloons share a colour [Certain].
- **Edge cases the output must handle:**
  - no equal neighbours (0);
  - one long run of one colour;
  - a single balloon.

**Common wrong turn here:** thinking removals can create new equal neighbours across different runs (they cannot: runs are separated by a different colour that stays).

## 3. Brute force
Try every subset of balloons to remove, keep those that leave no equal neighbours, and take the cheapest. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** forgetting that removing a balloon makes its two neighbours adjacent.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** a DP over (index, last kept colour), correct but unnecessary.

## 5. Redundancy
> The subset search mixes choices across runs that never interact, though within each maximal run of one colour exactly one balloon must stay, so keeping the most expensive one and removing the rest is optimal.

**Common wrong turn here:** "subsets are many" without splitting into runs.

## 6. Tool and invariant
> For each maximal run of equal colours, the cost is the run's total minus its maximum; the answer is the sum over runs.

**Common wrong turn here:** subtracting the maximum of the whole array instead of each run.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Walk the string keeping the run's sum and max.
2. When the colour changes, add `sum − max` and start a new run.
3. Add the last run and return.

| Input | Expected | What it catches |
|---|---|---|
| `colors = "abaac", neededTime = [1, 2, 3, 4, 5]` | `3` | the ordinary case |
| `colors = "abc", neededTime = [1, 2, 3]` | `0` | nothing to remove |
| `colors = "aabaa", neededTime = [1, 2, 3, 4, 1]` | `2` | two separate runs |
| `colors = "a", neededTime = [5]` | `0` | one balloon |
| `colors = "aaaa", neededTime = [3, 1, 4, 2]` | `6` | one long run, keep the most expensive |
| `colors = "bbbaaa", neededTime = [4, 9, 3, 8, 8, 9]` | `23` | runs next to each other |

**Common wrong turn here:** no run longer than two.

## If you got stuck
- **At step 3:** a comprehension gap. In "aaaa", which balloon should stay?
- **At step 5:** the real algorithmic difficulty here is small: one survivor per run, the most expensive.
- **At step 7:** an implementation problem. Do not forget the final run.
