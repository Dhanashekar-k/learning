# 2092. Find All People With Secret: model 7-step loop

[LeetCode 2092](https://leetcode.com/problems/find-all-people-with-secret/) · Test 6, cold · Best tool: union-find per time group with resets (Days 25 and 40).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 10^5; up to 10^5 meetings `[x, y, time]`; 1 ≤ firstPerson ≤ n − 1 [Likely].
- Sorting meetings and processing each time group once is O(M log M) [Certain].

**Common wrong turn here:** processing meetings one by one in time order, which misses chains among meetings at the same time.

## 2. Contract
- **Input:** n, `meetings`, firstPerson. Person 0 knows the secret and tells firstPerson at time 0; at any meeting, a knower shares instantly, and sharing chains within the same time.
- **Output:** every person who knows the secret after all meetings, in any order [Certain].
- **Edge cases the output must handle:**
  - a chain of meetings at one time;
  - a meeting between two non-knowers that later becomes relevant (it must not count retroactively);
  - several meetings at different times with the same pair.

**Common wrong turn here:** letting knowledge flow backwards in time.

## 3. Brute force
Group meetings by time in increasing order; within a group, repeatedly scan its meetings and spread the secret across any meeting with a knower until nothing changes. Time O(Σ group size^2), space O(n) [Certain].

**Common wrong turn here:** a single scan per group.

## 4. Target complexity
O(M log M + M α(n)) [Certain].

**Common wrong turn here:** a global union-find without resets, which connects people across times.

## 5. Redundancy
> Re-scanning a time group until stable repeats work, though the people who learn at that time are exactly those connected to a knower through that group's meetings, which union-find (or BFS) finds in one pass, after which non-knowers are reset.

**Common wrong turn here:** "scans repeat" without per-group connectivity.

## 6. Tool and invariant
> Keep a union-find where everyone who knows is in 0's set; for each time group, union all its pairs, then reset every person in the group whose root is not 0's root back to their own singleton.

**Common wrong turn here:** resetting everyone in the group, including new knowers.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Union 0 and firstPerson; sort meetings by time.
2. For each group: union pairs; reset group members not connected to 0.
3. Return everyone connected to 0.

| Input | Expected | What it catches |
|---|---|---|
| `n = 6, meetings = [[1, 2, 5], [2, 3, 8], [1, 5, 10]], firstPerson = 1` | `[0, 1, 2, 3, 5]` | the ordinary case |
| `n = 4, meetings = [[3, 1, 3], [1, 2, 2], [0, 3, 3]], firstPerson = 3` | `[0, 1, 3]` | same-time chain, earlier meeting does not count |
| `n = 5, meetings = [[3, 4, 2], [1, 2, 1], [2, 3, 1]], firstPerson = 1` | `[0, 1, 2, 3, 4]` | chain at time 1 then time 2 |
| `n = 3, meetings = [[0, 1, 1]], firstPerson = 2` | `[0, 1, 2]` | one meeting |
| `n = 4, meetings = [[1, 2, 1], [0, 1, 2]], firstPerson = 3` | `[0, 1, 3]` | no retroactive sharing |

**Common wrong turn here:** comparing order; the checker sorts.

## If you got stuck
- **At step 3:** a comprehension gap. In the second test, why doesn't person 2 learn?
- **At step 5:** the real algorithmic difficulty. Connectivity within a time group, then undo what did not reach a knower.
- **At step 7:** an implementation problem. Reset only the people in the current group who are not connected to 0.
