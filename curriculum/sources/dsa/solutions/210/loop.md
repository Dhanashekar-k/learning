# 210. Course Schedule II: model 7-step loop

[LeetCode 210](https://leetcode.com/problems/course-schedule-ii/) · Day 24, core · Tools allowed: Days 1 to 24 (topological sort, Day 24).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 2000 courses and about 2000·1999 possible pairs (distinct) [Likely].
- Kahn's algorithm is O(V + E); repeated full scans are O(V·(V + E)) [Certain].

**Common wrong turn here:** returning a partial order when a cycle exists.

## 2. Contract
- **Input:** `numCourses` and `prerequisites` (`[a, b]`: b before a).
- **Output:** any ordering of all courses that respects every prerequisite, or `[]` if impossible; several orderings may be valid [Certain].
- **Edge cases the output must handle:**
  - no prerequisites (any permutation);
  - a cycle (`[]`);
  - several valid orders.

**Common wrong turn here:** reversing the DFS post-order in the wrong direction, which outputs dependents first.

## 3. Brute force
Repeated passes: append any course whose prerequisites are all already in the output, until a pass adds nothing; return the output if it holds every course, else `[]`. Time O(V·(V + E)), space O(V + E) [Certain].

**Common wrong turn here:** appending a course twice.

## 4. Target complexity
O(V + E) [Certain].

**Common wrong turn here:** sorting courses by number of prerequisites, which does not respect chains.

## 5. Redundancy
> The passes re-check blocked courses, though a course becomes ready exactly when its in-degree drops to zero, which can be detected as each prerequisite is output.

**Common wrong turn here:** "passes repeat" without in-degrees.

## 6. Tool and invariant
> Kahn's algorithm: output courses in the order they reach in-degree 0; every course is output after all its prerequisites, and the output has all courses exactly when there is no cycle.

**Common wrong turn here:** returning the partial order instead of `[]` when some courses were never output.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build `adj[b] → a` and in-degrees.
2. Queue zeros; pop into `order`; decrement dependents; queue new zeros.
3. Return `order` if its length is numCourses, else `[]`.

| Input | Expected | What it catches |
|---|---|---|
| `numCourses = 2, prerequisites = [[1, 0]]` | `[0, 1]` | the ordinary case |
| `numCourses = 4, prerequisites = [[1, 0], [2, 0], [3, 1], [3, 2]]` | `[0, 1, 2, 3]` | several valid orders |
| `numCourses = 1, prerequisites = []` | `[0]` | one course |
| `numCourses = 2, prerequisites = [[1, 0], [0, 1]]` | `[]` | a cycle |
| `numCourses = 3, prerequisites = []` | `[0, 1, 2]` | no constraints |

**Common wrong turn here:** expecting one exact order; the checker accepts any valid one.

## If you got stuck
- **At step 3:** a comprehension gap. List a valid order for the second test by hand.
- **At step 5:** the real algorithmic difficulty here is small: the Course Schedule check, recording the order.
- **At step 7:** an implementation problem. Return `[]` on a cycle.
