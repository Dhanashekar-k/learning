# 2050. Parallel Courses III: model 7-step loop

[LeetCode 2050](https://leetcode.com/problems/parallel-courses-iii/) · Day 40 · Tools allowed: Days 1 to 40 (topological order with values, Days 24 and 40).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 5·10^4; up to 5·10^4 relations forming a DAG; 1 ≤ time[i] ≤ 10^4 [Likely].
- Longest weighted path in a DAG: O(n + E) with a topological order [Certain].

**Common wrong turn here:** summing all times (courses can run in parallel).

## 2. Contract
- **Input:** n, `relations = [prev, next]` (1-indexed), `time`.
- **Output:** the minimum months to finish all courses when any number can run at once after their prerequisites finish [Certain].
- **Edge cases the output must handle:**
  - no relations (the longest single course);
  - a long chain;
  - a course with several prerequisites (wait for the slowest).

**Common wrong turn here:** waiting for the fastest prerequisite instead of the slowest.

## 3. Brute force
Bellman-Ford style: `finish[v] = time[v] + max(finish[u])` over prerequisites, relaxed over all relations n times. Time O(n · E), space O(n) [Certain].

**Common wrong turn here:** a single pass over the relations in input order.

## 4. Target complexity
O(n + E) [Certain].

**Common wrong turn here:** BFS by levels, which ignores different course times.

## 5. Redundancy
> Repeated relaxation revisits settled courses, though in topological order every prerequisite is final before its dependants, so one pass suffices.

**Common wrong turn here:** "relaxations repeat" without the topological order.

## 6. Tool and invariant
> Kahn's algorithm: when course u is popped, `finish[u]` is final (all prerequisites done); push `finish[u]` into each dependant's start time `start[v] = max(start[v], finish[u])`; the answer is the largest finish.

**Common wrong turn here:** initialising finish with 0 instead of the course's own time.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. In-degrees and adjacency; `start = [0] · n`.
2. Kahn's order: `finish[u] = start[u] + time[u]`; relax dependants; decrement in-degrees.
3. Return `max(finish)`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 3, relations = [[1, 3], [2, 3]], time = [3, 2, 5]` | `8` | wait for the slower prerequisite |
| `n = 5, relations = [[1, 5], [2, 5], [3, 5], [3, 4], [4, 5]], time = [1, 2, 3, 4, 5]` | `12` | the ordinary case |
| `n = 1, relations = [], time = [7]` | `7` | one course |
| `n = 3, relations = [], time = [1, 2, 3]` | `3` | all parallel |
| `n = 3, relations = [[1, 2], [2, 3]], time = [1, 1, 1]` | `3` | a chain |

**Common wrong turn here:** no test with several prerequisites.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test on a timeline.
- **At step 5:** the real algorithmic difficulty here is small: longest path in a DAG via topological order.
- **At step 7:** an implementation problem. Convert 1-indexed courses; finish = start + own time.
