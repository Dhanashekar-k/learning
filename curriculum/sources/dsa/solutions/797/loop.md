# 797. All Paths From Source to Target: model 7-step loop

[LeetCode 797](https://leetcode.com/problems/all-paths-from-source-to-target/) · Day 25, mixed (unlabelled practice) · Best tool: backtracking DFS on a DAG, taught on Days 19 and 24.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n from 2 to 15 nodes; the graph is a DAG given as adjacency lists [Likely].
- The number of paths can be exponential (about 2^(n−2) in a complete DAG), so the output size dominates [Certain].

**Common wrong turn here:** adding a visited set, which is unnecessary in a DAG and wrongly blocks other paths through a node.

## 2. Contract
- **Input:** `graph`, where `graph[i]` lists the nodes reachable from i in one step.
- **Output:** every path from node 0 to node n − 1, any order [Certain].
- **Edge cases the output must handle:**
  - two nodes;
  - no path (empty list);
  - several paths sharing nodes.

**Common wrong turn here:** marking nodes visited globally, which drops paths.

## 3. Brute force
Enumerate every sequence of distinct nodes that starts at 0 and ends at n − 1, keeping those whose consecutive pairs are edges. Time O(n!·n) in the worst case, space O(n) [Certain].

**Common wrong turn here:** forgetting that a path must start at 0.

## 4. Target complexity
O(2^n · n), proportional to the output [Certain].

**Common wrong turn here:** expecting polynomial time.

## 5. Redundancy
> The brute force builds sequences that use non-edges, though a path can only continue along `graph[last]`, so the search should extend paths edge by edge.

**Common wrong turn here:** "too many sequences" without following edges.

## 6. Tool and invariant
> Backtracking DFS from 0: `path` is always a valid path from 0; for each next node in `graph[last]`, append, recurse, pop; record a copy when the last node is n − 1. Acyclicity guarantees termination without a visited set.

**Common wrong turn here:** recording `path` itself instead of a copy.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `path = [0]`, `out = []`.
2. `go(u)`: if `u == n − 1`, record a copy; else for v in `graph[u]`: append v, `go(v)`, pop.
3. Return `out`.

| Input | Expected | What it catches |
|---|---|---|
| `graph = [[1, 2], [3], [3], []]` | `[[0, 1, 3], [0, 2, 3]]` | the ordinary case |
| `graph = [[4, 3, 1], [3, 2, 4], [3], [4], []]` | `[[0, 4], [0, 3, 4], [0, 1, 3, 4], [0, 1, 2, 3, 4], [0, 1, 4]]` | shared nodes |
| `graph = [[1], []]` | `[[0, 1]]` | two nodes |
| `graph = [[1, 2], [2], []]` | `[[0, 1, 2], [0, 2]]` | a skip edge |
| `graph = [[], []]` | `[]` | no path |

**Common wrong turn here:** comparing order; the checker sorts paths.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the second test and list the paths.
- **At step 5:** the real algorithmic difficulty here is small: extend along edges only.
- **At step 7:** an implementation problem. No visited set; copy the path when recording.
