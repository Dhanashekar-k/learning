# 1235. Maximum Profit in Job Scheduling: model 7-step loop

[LeetCode 1235](https://leetcode.com/problems/maximum-profit-in-job-scheduling/) · Day 33, optional · Tools allowed: Days 1 to 33 (state-machine DP and memoised search, Day 33)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 5 · 10^4, times up to 10^9 [Likely].
- Sort by end time and binary search: O(n log n) [Certain].

**Common wrong turn here:** greedy by earliest end (that maximises count, not profit).

## 2. Contract
- **Input:** `startTime`, `endTime`, `profit`.
- **Output:** the maximum profit of non-overlapping jobs (ending at t and starting at t do not overlap) [Certain].
- **Edge cases the output must handle:**
  - touching intervals;
  - one long job beats many short ones;
  - identical intervals.

**Common wrong turn here:** treating touching intervals as overlapping.

## 3. Brute force
Try every subset and check that no two overlap. Time O(2^n · n²), space O(n) [Certain].

**Common wrong turn here:** checking only adjacent jobs in input order.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** nothing faster with comparison sorting.

## 5. Redundancy
> Subsets are tried blindly, though after sorting by end time the best profit using jobs that end by job i is either the best without job i or profit_i plus the best among jobs ending by its start.

**Common wrong turn here:** not naming the compatible prefix.

## 6. Tool and invariant
> best[k] = max profit using the first k jobs by end time; the compatible prefix for job i is found by binary search for the last end ≤ start_i.

**Common wrong turn here:** searching with < instead of ≤ (touching jobs are compatible).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort jobs by end; ends list.
2. best[k + 1] = max(best[k], profit + best[bisect_right(ends, start)]).
3. Return best[n].

| Input | Expected | What it catches |
|---|---|---|
| `startTime = [1, 2, 3, 3], endTime = [3, 4, 5, 6], profit = [50, 10, 40, 70]` | `120` | the ordinary case |
| `startTime = [1, 2, 3, 4, 6], endTime = [3, 5, 10, 6, 9], profit = [20, 20, 100, 70, 60]` | `150` | long job wins |
| `startTime = [1, 1, 1], endTime = [2, 3, 4], profit = [5, 6, 4]` | `6` | all overlap |
| `startTime = [1], endTime = [2], profit = [7]` | `7` | one job |

**Common wrong turn here:** no touching-intervals test.

## If you got stuck
- **At step 3:** a comprehension gap. Sort the first test by end time.
- **At step 5:** the real algorithmic difficulty. What is the best answer that ends by a given time?
- **At step 7:** an implementation problem. Binary search with ≤.
