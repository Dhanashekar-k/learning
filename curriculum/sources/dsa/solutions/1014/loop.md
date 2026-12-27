# 1014. Best Sightseeing Pair: model 7-step loop

[LeetCode 1014](https://leetcode.com/problems/best-sightseeing-pair/) · Day 44 (review) · Tools allowed: Days 1 to 44 (running maximum / Kadane-style DP, Day 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 5·10^4; 1 ≤ values[i] ≤ 1000 [Likely].
- O(n^2) pairs is 1.25·10^9: too slow. One pass is O(n) [Certain].

**Common wrong turn here:** taking the two largest values regardless of their distance.

## 2. Contract
- **Input:** `values`.
- **Output:** the maximum of values[i] + values[j] + i − j over i < j [Certain].
- **Edge cases the output must handle:**
  - n = 2;
  - all equal values (adjacent pair wins);
  - the best i is far from the best j.

**Common wrong turn here:** allowing i = j.

## 3. Brute force
Try every pair i < j. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** j − i in the wrong direction.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** sorting, which destroys the index terms.

## 5. Redundancy
> For each j the brute force tries every earlier i, though the score splits as (values[i] + i) + (values[j] − j), so only the largest values[i] + i seen so far matters.

**Common wrong turn here:** "pairs repeat" without separating the i and j terms.

## 6. Tool and invariant
> Scan j from 1, keeping `best_i` = max(values[i] + i) over i < j; the answer is the max of `best_i + values[j] − j`.

**Common wrong turn here:** updating best_i before using it for the same j.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `best_i = values[0]`, `ans = 0`.
2. For j ≥ 1: `ans = max(ans, best_i + values[j] − j)`, then `best_i = max(best_i, values[j] + j)`.
3. Return ans.

| Input | Expected | What it catches |
|---|---|---|
| `values = [8, 1, 5, 2, 6]` | `11` | the ordinary case |
| `values = [1, 2]` | `2` | n = 2 |
| `values = [1, 1]` | `1` | equal values |
| `values = [2, 2, 2]` | `3` | adjacent pair wins |
| `values = [1, 3, 5]` | `7` | best pair at the end |

**Common wrong turn here:** no n = 2 test.

## If you got stuck
- **At step 3:** a comprehension gap. Score every pair of the first test.
- **At step 5:** the real algorithmic difficulty here is small: split the score into an i part and a j part.
- **At step 7:** an implementation problem. Use best_i before updating it.
