# 1192. Critical Connections in a Network: model 7-step loop

[LeetCode 1192](https://leetcode.com/problems/critical-connections-in-a-network/) · Day 40 · Tools allowed: Days 1 to 40 (bridges with discovery times and low-links, Day 40).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 10^5; n − 1 ≤ connections ≤ 10^5; the graph is connected with no repeated edges [Likely].
- Removing each edge and testing connectivity is O(E · (n + E)) = 2·10^10: too slow. Tarjan's bridge algorithm is O(n + E); recursion can be 10^5 deep [Certain].

**Common wrong turn here:** recursive DFS with the default recursion limit.

## 2. Contract
- **Input:** n, `connections` (undirected).
- **Output:** every edge whose removal disconnects the graph, in any order (each edge in either orientation) [Certain].
- **Edge cases the output must handle:**
  - a tree (every edge is a bridge);
  - a single cycle (no bridges);
  - a bridge between two cycles.

**Common wrong turn here:** treating the edge back to the DFS parent as a back edge.

## 3. Brute force
For each edge, remove it and check with a BFS whether everything is still reachable. Time O(E · (n + E)), space O(n + E) [Certain].

**Common wrong turn here:** running the connectivity check from every vertex after each removal, which adds another factor of n.

## 4. Target complexity
O(n + E) [Certain].

**Common wrong turn here:** union-find, which detects cycles but not bridges directly.

## 5. Redundancy
> Re-running a search for every edge repeats the whole traversal, though one DFS records each vertex's discovery time and the earliest discovery time reachable from its subtree using one back edge, and a tree edge is a bridge exactly when the child's subtree cannot reach above the child.

**Common wrong turn here:** "searches repeat" without the low-link value.

## 6. Tool and invariant
> `low[v]` = min discovery time reachable from v's subtree using tree edges down and at most one back edge; a tree edge (u, v) is a bridge exactly when `low[v] > disc[u]`.

**Common wrong turn here:** using `≥` (that is the articulation-point test).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Iterative DFS from 0 with an explicit stack of (vertex, parent edge, neighbour index).
2. On a back edge (not the parent edge), lower low[u]; when a child finishes, lower low[parent] and test the bridge condition.
3. Return the bridges.

| Input | Expected | What it catches |
|---|---|---|
| `n = 4, connections = [[0, 1], [1, 2], [2, 0], [1, 3]]` | `[[1, 3]]` | the ordinary case |
| `n = 2, connections = [[0, 1]]` | `[[0, 1]]` | single edge |
| `n = 3, connections = [[0, 1], [1, 2], [2, 0]]` | `[]` | a cycle |
| `n = 5, connections = [[0, 1], [1, 2], [2, 3], [3, 4]]` | `[[0, 1], [1, 2], [2, 3], [3, 4]]` | a path |
| `n = 6, connections = [[0, 1], [1, 2], [2, 0], [2, 3], [3, 4], [4, 5], [5, 3]]` | `[[2, 3]]` | bridge between cycles |

**Common wrong turn here:** comparing order; the checker sorts edges and endpoints.

## If you got stuck
- **At step 3:** a comprehension gap. Which edges in the last test lie on no cycle?
- **At step 5:** the real algorithmic difficulty. Define low[v] and say when a subtree is "stuck" below its parent.
- **At step 7:** an implementation problem. Skip the parent edge by edge id, not by vertex; use strict `>`.
