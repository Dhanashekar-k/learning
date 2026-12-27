# 1986. Minimum Number of Work Sessions to Finish the Tasks: model 7-step loop

[LeetCode 1986](https://leetcode.com/problems/minimum-number-of-work-sessions-to-finish-the-tasks/) · Day 43, optional · Tools allowed: Days 1 to 43 (interval and bitmask DP, Day 43)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 14, tasks ≤ sessionTime ≤ 15 [Likely].
- 2^14 masks; O(2^n · n) with a (sessions, load) state [Certain].

**Common wrong turn here:** first-fit decreasing (a heuristic that can use an extra session).

## 2. Contract
- **Input:** `tasks`, sessionTime.
- **Output:** the minimum number of sessions [Certain].
- **Edge cases the output must handle:**
  - everything fits in one;
  - each task needs its own;
  - greedy trap.

**Common wrong turn here:** splitting a task across sessions.

## 3. Brute force
Backtracking: place tasks (largest first) into existing sessions or a new one, pruning when the session count reaches the best. Time exponential, space O(n) [Certain].

**Common wrong turn here:** no pruning (fine for small n, slow otherwise).

## 4. Target complexity
O(2^n · n) [Certain].

**Common wrong turn here:** O(3^n) with submask DP (also fine).

## 5. Redundancy
> Backtracking revisits the same set of placed tasks in many orders, though for a set of finished tasks only (sessions used, load of the open session) matters, and the lexicographically smallest pair dominates.

**Common wrong turn here:** not naming the dominance of (count, load).

## 6. Tool and invariant
> best[mask] = lexicographically smallest (sessions, open load) for doing the tasks in mask; adding task i either fits in the open session or opens a new one.

**Common wrong turn here:** minimising load first.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. best[0] = (1, 0).
2. For each mask and unused task, update best[mask | bit].
3. Return best[full].sessions.

| Input | Expected | What it catches |
|---|---|---|
| `tasks = [1, 2, 3], sessionTime = 3` | `2` | the ordinary case |
| `tasks = [3, 1, 3, 1, 1], sessionTime = 8` | `2` | two sessions |
| `tasks = [1, 2, 3, 4, 5], sessionTime = 15` | `1` | one session |
| `tasks = [5, 5, 5], sessionTime = 5` | `3` | one each |

**Common wrong turn here:** no one-each test.

## If you got stuck
- **At step 3:** a comprehension gap. Pack the second test by hand.
- **At step 5:** the real algorithmic difficulty. What do you need to know about a finished set of tasks?
- **At step 7:** an implementation problem. Compare (sessions, load) lexicographically.
