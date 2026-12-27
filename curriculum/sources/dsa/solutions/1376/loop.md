# 1376. Time Needed to Inform All Employees: model 7-step loop

[LeetCode 1376](https://leetcode.com/problems/time-needed-to-inform-all-employees/) · Day 34 (mixed set) · Tools allowed: Days 1 to 34 (tree traversal, Days 16-17; memoisation, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; `manager` forms a tree rooted at headID; 0 ≤ informTime[i] ≤ 1000, and it is 0 for employees with no subordinates [Likely].
- Walking up from every employee is O(n · h), up to 5·10^9 on a chain: too slow. One traversal is O(n) [Certain].

**Common wrong turn here:** summing all informTime values, which ignores that subordinates are informed in parallel.

## 2. Contract
- **Input:** n, headID, `manager` (−1 for the head), `informTime`.
- **Output:** the minutes until every employee has heard the news [Certain].
- **Edge cases the output must handle:**
  - one employee (0);
  - a flat company (the head's time);
  - a long chain (the sum along it).

**Common wrong turn here:** counting the informTime of the leaf employees on a path.

## 3. Brute force
For each employee, walk up to the head, summing informTime of each manager on the way; take the maximum. Time O(n · h), space O(1) [Certain].

**Common wrong turn here:** adding the employee's own informTime.

## 4. Target complexity
O(n) time and space [Certain].

**Common wrong turn here:** Dijkstra from the head, correct but unnecessary on a tree.

## 5. Redundancy
> Walking up from every employee repeats the same upper part of the tree, though the time at which a manager hears the news is shared by all of their subordinates, so computing it once per employee from the top down suffices.

**Common wrong turn here:** "walks repeat" without naming "time this employee is informed" as the value.

## 6. Tool and invariant
> BFS from the head over the children lists: an employee is informed at `time[manager] + informTime[manager]`; the answer is the largest time.

**Common wrong turn here:** recursive DFS on a 10^5-deep chain without raising the limit.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build children lists from `manager`.
2. BFS from headID with time 0, giving each child its parent's time plus the parent's informTime.
3. Return the maximum time.

| Input | Expected | What it catches |
|---|---|---|
| `n = 1, headID = 0, manager = [-1], informTime = [0]` | `0` | one employee |
| `n = 6, headID = 2, manager = [2, 2, -1, 2, 2, 2], informTime = [0, 0, 1, 0, 0, 0]` | `1` | flat company |
| `n = 7, headID = 6, manager = [1, 2, 3, 4, 5, 6, -1], informTime = [0, 6, 5, 4, 3, 2, 1]` | `21` | a chain |
| `n = 4, headID = 0, manager = [-1, 0, 0, 1], informTime = [3, 2, 0, 0]` | `5` | the longest path is not the widest branch |
| `n = 3, headID = 1, manager = [1, -1, 1], informTime = [0, 5, 0]` | `5` | head not at index 0 |

**Common wrong turn here:** no test where the head is not employee 0.

## If you got stuck
- **At step 3:** a comprehension gap. Compute when each employee hears the news in the fourth test.
- **At step 5:** the real algorithmic difficulty here is small: the answer is the heaviest root-to-leaf path.
- **At step 7:** an implementation problem. Use an iterative traversal for deep trees.
