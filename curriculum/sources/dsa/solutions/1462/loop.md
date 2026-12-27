# 1462. Course Schedule IV: model 7-step loop

[LeetCode 1462](https://leetcode.com/problems/course-schedule-iv/) · Day 39 · Tools allowed: Days 1 to 39 (transitive closure / Floyd-Warshall, Day 39; topological order, Day 24).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ numCourses ≤ 100; prerequisites form a DAG; up to 10^4 queries [Likely].
- A search per query is O(Q · (n + E)) ≈ 5·10^7: slow in Python. Precomputing reachability is O(n^3) = 10^6 or O(n · (n + E)) [Certain].

**Common wrong turn here:** answering only direct prerequisites.

## 2. Contract
- **Input:** numCourses, `prerequisites = [a, b]` (a must come before b), `queries = [u, v]`.
- **Output:** for each query, whether u is a direct or indirect prerequisite of v [Certain].
- **Edge cases the output must handle:**
  - no prerequisites at all;
  - reverse direction queries (False);
  - indirect chains.

**Common wrong turn here:** treating the relation as symmetric.

## 3. Brute force
For each query, BFS from u along prerequisite edges and see whether v is reached. Time O(Q · (n + E)), space O(n + E) [Certain].

**Common wrong turn here:** searching from v instead of u (then edges must be reversed).

## 4. Target complexity
O(n · (n + E) + Q) or O(n^3 + Q) [Certain].

**Common wrong turn here:** caching per query pair instead of per source.

## 5. Redundancy
> Searching from u for each query repeats the same traversal whenever u recurs, though there are only n possible sources, so the full reachability table answers every query in O(1).

**Common wrong turn here:** "searches repeat" without precomputing reachability.

## 6. Tool and invariant
> Boolean Floyd-Warshall: after processing intermediate k, `reach[i][j]` is true when j is reachable from i through intermediates in 0..k; update `reach[i][j] |= reach[i][k] and reach[k][j]`.

**Common wrong turn here:** k not in the outer loop.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `reach[a][b] = True` for each prerequisite.
2. Closure with k outermost.
3. Answer `reach[u][v]` for each query.

| Input | Expected | What it catches |
|---|---|---|
| `numCourses = 2, prerequisites = [[1, 0]], queries = [[0, 1], [1, 0]]` | `[False, True]` | direction |
| `numCourses = 2, prerequisites = [], queries = [[1, 0], [0, 1]]` | `[False, False]` | no prerequisites |
| `numCourses = 3, prerequisites = [[1, 2], [1, 0], [2, 0]], queries = [[1, 0], [1, 2]]` | `[True, True]` | the ordinary case |
| `numCourses = 3, prerequisites = [[0, 1], [1, 2]], queries = [[0, 2], [2, 0]]` | `[True, False]` | indirect chain |
| `numCourses = 4, prerequisites = [[0, 1], [2, 3]], queries = [[0, 3]]` | `[False]` | separate chains |

**Common wrong turn here:** no indirect-chain test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the edges of the fourth test.
- **At step 5:** the real algorithmic difficulty here is small: precompute reachability once.
- **At step 7:** an implementation problem. k outermost.
