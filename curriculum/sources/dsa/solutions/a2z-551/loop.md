# Shortest Job First: model 7-step loop

[Shortest Job First (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/shortest-job-first/1) · Day 32, optional · Tools allowed: Days 1 to 32 (greedy with an exchange argument, Day 32)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: all processes arrive at time 0 and run without preemption; return the floor of the average waiting time under shortest-job-first; signature `shortestJobFirst(self, bt)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Unclear].
- Sorting, O(n log n) [Certain].

**Common wrong turn here:** running jobs in input order.

## 2. Contract
- **Input:** burst times `bt`.
- **Output:** floor(total waiting time / n) under SJF [Certain].
- **Edge cases the output must handle:**
  - one job (0);
  - equal bursts;
  - floor of a fractional average.

**Common wrong turn here:** rounding instead of flooring.

## 3. Brute force
Try every order and take the minimum total waiting time (SJF's total equals that minimum). Time O(n! · n), space O(n) [Certain].

**Common wrong turn here:** including a job's own burst in its waiting time.

## 4. Target complexity
O(n log n) [Certain].

**Common wrong turn here:** nothing faster with comparison sorting.

## 5. Redundancy
> Trying orders ignores the exchange argument: swapping an adjacent longer-then-shorter pair always lowers total waiting, so ascending order is optimal.

**Common wrong turn here:** not naming the adjacent swap.

## 6. Tool and invariant
> In ascending order, job i waits for the sum of the i shorter bursts before it; total waiting = Σ prefix sums.

**Common wrong turn here:** adding the current job's burst before recording its wait.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort bt.
2. Accumulate waits as prefix sums.
3. Return total // n.

| Input | Expected | What it catches |
|---|---|---|
| `bt = [4, 3, 7, 1, 2]` | `4` | the ordinary case |
| `bt = [1, 2, 3, 4]` | `2` | floor of 2.5 |
| `bt = [5]` | `0` | one job |
| `bt = [3, 3]` | `1` | equal bursts |

**Common wrong turn here:** no fractional-average test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute the waits for [1, 2, 3, 4].
- **At step 5:** the real algorithmic difficulty. What happens if two adjacent jobs are swapped?
- **At step 7:** an implementation problem. Floor at the end.
