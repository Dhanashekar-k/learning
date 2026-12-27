# 1029. Two City Scheduling: model 7-step loop

[LeetCode 1029](https://leetcode.com/problems/two-city-scheduling/) · Test 5, cold · Best tool: greedy by cost difference (Day 32).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2n people with 1 ≤ n ≤ 50; costs from 1 to 1000 [Likely].
- C(100, 50) ≈ 10^29 assignments is impossible; sorting is O(n log n), a DP is O(n^2) [Certain].

**Common wrong turn here:** sending each person to their cheaper city, which ignores the n / n split.

## 2. Contract
- **Input:** `costs[i] = [costA, costB]`.
- **Output:** the minimum total cost with exactly n people in each city [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - everyone prefers the same city;
  - ties in the cost difference.

**Common wrong turn here:** sorting by costA alone.

## 3. Brute force
Try every way to choose n people for city A. Time O(C(2n, n) · n), space O(n) [Certain].

**Common wrong turn here:** allowing unequal splits.

## 4. Target complexity
O(n log n) time, O(1) extra space [Certain].

**Common wrong turn here:** a min-cost flow.

## 5. Redundancy
> Enumerating splits ignores that the total equals the sum of all B costs plus the (A − B) differences of the people sent to A, so the best split simply sends the n people with the smallest A − B to A.

**Common wrong turn here:** "splits are many" without rewriting the total around the difference.

## 6. Tool and invariant
> Sort by `costA − costB`; the first n go to A and the rest to B, because total = Σ costB + Σ over A-people (costA − costB), minimised by the n smallest differences.

**Common wrong turn here:** sorting by absolute difference.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort costs by a − b.
2. Sum a for the first half and b for the second half.
3. Return the sum.

| Input | Expected | What it catches |
|---|---|---|
| `costs = [[10, 20], [30, 200], [400, 50], [30, 20]]` | `110` | the ordinary case |
| `costs = [[259, 770], [448, 54], [926, 667], [184, 139], [840, 118], [577, 469]]` | `1859` | larger mix |
| `costs = [[1, 2], [3, 4]]` | `5` | n = 1 |
| `costs = [[5, 1], [1, 5]]` | `2` | opposite preferences |
| `costs = [[10, 1], [20, 1], [30, 1], [40, 1]]` | `32` | everyone prefers B |

**Common wrong turn here:** no test where everyone prefers the same city.

## If you got stuck
- **At step 3:** a comprehension gap. Try all six splits of the first test.
- **At step 5:** the real algorithmic difficulty. Rewrite the total as "everyone to B, then pay the difference for those moved to A".
- **At step 7:** an implementation problem. Sort by signed difference.
