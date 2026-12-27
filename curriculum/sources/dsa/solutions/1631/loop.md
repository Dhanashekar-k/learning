# 1631. Path With Minimum Effort: model 7-step loop

[LeetCode 1631](https://leetcode.com/problems/path-with-minimum-effort/) · Day 25, core · Tools allowed: Days 1 to 25 (Dijkstra with a minimax cost, Day 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Grid up to 100 × 100; heights from 1 to 10^6 [Likely].
- 10^4 cells and about 4·10^4 edges: Dijkstra is O(E log V); binary search plus BFS is O(E log H) with H = 10^6 [Certain].

**Common wrong turn here:** minimising the sum of differences, which is a different problem.

## 2. Contract
- **Input:** `heights`.
- **Output:** the minimum, over all paths from the top-left to the bottom-right cell (4 directions), of the largest absolute height difference between consecutive cells on the path [Certain].
- **Edge cases the output must handle:**
  - one cell (0);
  - a flat path exists (0);
  - a detour with smaller steps beats the direct route.

**Common wrong turn here:** restricting moves to right and down.

## 3. Brute force
Sort the distinct edge differences; for each in increasing order, test with BFS whether the end is reachable using only edges at most that large; the first success is the answer. Time O(E · (V + E)), space O(V + E) [Certain].

**Common wrong turn here:** testing thresholds that are not edge differences (still correct with binary search, wasteful in a linear scan).

## 4. Target complexity
O(E log V) [Certain].

**Common wrong turn here:** DFS over all paths.

## 5. Redundancy
> The brute force reruns a full BFS for every threshold, though Dijkstra with "path cost = largest step so far" settles cells in order of their best achievable effort, so one search suffices.

**Common wrong turn here:** "BFS repeats" without seeing that max-of-path is a valid Dijkstra cost.

## 6. Tool and invariant
> Dijkstra where the cost of reaching a neighbour is `max(current effort, |height difference|)`; this cost never decreases along a path, so the first time a cell is popped its effort is optimal, and the answer is the target's effort.

**Common wrong turn here:** adding the difference to the effort instead of taking the max.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `effort` grid of infinity, start 0; heap `[(0, 0, 0)]`.
2. Pop `(e, r, c)`; return e at the target; skip stale entries.
3. For each neighbour: `ne = max(e, |h − h'|)`; if smaller than its effort, update and push.

| Input | Expected | What it catches |
|---|---|---|
| `heights = [[1, 2, 2], [3, 8, 2], [5, 3, 5]]` | `2` | the ordinary case |
| `heights = [[1, 2, 3], [3, 8, 4], [5, 3, 5]]` | `1` | a winding path |
| `heights = [[1, 2, 1, 1, 1], [1, 2, 1, 2, 1], [1, 2, 1, 2, 1], [1, 2, 1, 2, 1], [1, 1, 1, 2, 1]]` | `0` | a flat snake |
| `heights = [[5]]` | `0` | one cell |
| `heights = [[1, 10]]` | `9` | a forced big step |

**Common wrong turn here:** no test where the cheap path winds around.

## If you got stuck
- **At step 3:** a comprehension gap. Find the path in the first test whose biggest step is 2.
- **At step 5:** the real algorithmic difficulty. Dijkstra works for any path cost that never decreases when you extend the path, including the maximum.
- **At step 7:** an implementation problem. Use max, not plus; skip stale heap entries.
