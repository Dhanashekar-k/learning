# 207. Course Schedule: model 7-step loop

[LeetCode 207](https://leetcode.com/problems/course-schedule/) · Day 24, core · Tools allowed: Days 1 to 24 (topological sort and cycle detection, Day 24).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 2000 courses and 5000 prerequisite pairs, all distinct [Likely].
- Removing one free course per full scan of the edges is O(V·E) = 10^7: slow in Python. Kahn's algorithm with in-degree counts is O(V + E) [Certain].

**Common wrong turn here:** recursive DFS cycle detection without thinking about depth (a chain of 2000 courses).

## 2. Contract
- **Input:** `numCourses` and `prerequisites`, where `[a, b]` means b must come before a.
- **Output:** `True` if all courses can be finished, i.e. the prerequisite graph has no cycle [Certain].
- **Edge cases the output must handle:**
  - no prerequisites;
  - a two-course cycle;
  - a long cycle;
  - disconnected parts, one of which has a cycle.

**Common wrong turn here:** reading `[a, b]` as "a before b".

## 3. Brute force
Repeatedly scan all courses, removing any course whose prerequisites are all removed, until a full pass removes nothing; succeed if every course was removed. Time O(V·(V + E)), space O(V + E) [Certain].

**Common wrong turn here:** stopping after the first pass.

## 4. Target complexity
O(V + E) [Certain].

**Common wrong turn here:** checking for cycles from every node without remembering finished nodes (O(V·(V + E))).

## 5. Redundancy
> The scans re-examine courses that are still blocked, though a course becomes free only when its last prerequisite is removed, which an in-degree counter detects at that moment.

**Common wrong turn here:** "scans repeat" without counting remaining prerequisites.

## 6. Tool and invariant
> Kahn's algorithm: in-degree = number of unfinished prerequisites; start with all in-degree-0 courses; removing a course decrements its dependents and queues those that reach 0; all courses get removed exactly when there is no cycle.

**Common wrong turn here:** building edges in the wrong direction, so in-degrees count dependents instead of prerequisites.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `adj[b].append(a)` and `indeg[a] += 1` for each `[a, b]`.
2. Queue all courses with in-degree 0; pop, count, decrement dependents, queue new zeros.
3. Return `count == numCourses`.

| Input | Expected | What it catches |
|---|---|---|
| `numCourses = 2, prerequisites = [[1, 0]]` | `True` | one dependency |
| `numCourses = 2, prerequisites = [[1, 0], [0, 1]]` | `False` | a two-cycle |
| `numCourses = 1, prerequisites = []` | `True` | nothing to check |
| `numCourses = 3, prerequisites = [[0, 1], [1, 2], [2, 0]]` | `False` | a three-cycle |
| `numCourses = 4, prerequisites = [[1, 0], [2, 1], [3, 2]]` | `True` | a chain |

**Common wrong turn here:** no test with a cycle in one component and a clean chain in another (the checker's random graphs include them).

## If you got stuck
- **At step 3:** a comprehension gap. Draw arrows b → a for the fourth test and look for a loop.
- **At step 5:** the real algorithmic difficulty. Track how many prerequisites remain per course; a course unlocks when that hits 0.
- **At step 7:** an implementation problem. Edge from b to a, and compare the removed count with numCourses.
