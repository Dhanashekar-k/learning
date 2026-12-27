# 323. Number of Connected Components in an Undirected Graph: model 7-step loop

[LeetCode 323](https://leetcode.com/problems/number-of-connected-components-in-an-undirected-graph/) (Premium) · Day 28, coverage set · Tools allowed: Days 1 to 28 (DFS, Day 24; union-find, Day 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 2000 nodes; up to 5000 edges, no duplicates or self-loops [Likely].
- O(n + E) with DFS or union-find; repeated edge scans are O(n·E) = 10^7 [Certain].

**Common wrong turn here:** counting edges or nodes with edges instead of components.

## 2. Contract
- **Input:** n and `edges`.
- **Output:** the number of connected components [Certain].
- **Edge cases the output must handle:**
  - no edges (n components);
  - one node;
  - isolated nodes alongside larger components.

**Common wrong turn here:** forgetting isolated nodes, which never appear in `edges`.

## 3. Brute force
Give each node its own label; repeatedly scan all edges, setting both ends to the smaller label, until nothing changes; count distinct labels. Time O(n·E), space O(n) [Certain].

**Common wrong turn here:** a single scan, which misses long chains.

## 4. Target complexity
O(n + E) [Certain].

**Common wrong turn here:** all-pairs reachability.

## 5. Redundancy
> The label scans revisit settled edges, though one traversal from each unvisited node marks its whole component, and union-find merges components in one pass over the edges.

**Common wrong turn here:** "scans repeat" without naming either tool.

## 6. Tool and invariant
> Union-find: start with n components; each edge whose ends have different roots merges two components and lowers the count by one; at the end the count is the answer.

**Common wrong turn here:** decrementing the count even when the ends are already connected.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `parent = list(range(n))`, `count = n`.
2. For each edge: if the roots differ, union and `count −= 1`.
3. Return `count`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 5, edges = [[0, 1], [1, 2], [3, 4]]` | `2` | the ordinary case |
| `n = 5, edges = [[0, 1], [1, 2], [2, 3], [3, 4]]` | `1` | a chain |
| `n = 1, edges = []` | `1` | one node |
| `n = 3, edges = []` | `3` | no edges |
| `n = 4, edges = [[2, 3]]` | `3` | isolated nodes |

**Common wrong turn here:** no isolated-node test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test.
- **At step 5:** the real algorithmic difficulty here is small: count traversal starts or successful unions.
- **At step 7:** an implementation problem. Decrement only on a real merge.
