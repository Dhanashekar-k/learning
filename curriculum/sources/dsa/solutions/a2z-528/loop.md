# Connected Components: model 7-step loop

[Number of Provinces (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/number-of-provinces/1) · Day 22, optional · Tools allowed: Days 1 to 22 (grid DFS and BFS, Day 22); union-find is taught on Day 25

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: a V × V adjacency matrix with 1 on the diagonal; count the connected components; signature `numProvinces(self, adj)` [Unclear].

## 1. Constraints
- 1 ≤ V ≤ 500 [Unclear].
- Reading the matrix is already O(V²), so that is the target [Certain].

**Common wrong turn here:** counting edges or ones instead of components.

## 2. Contract
- **Input:** adjacency matrix `adj`.
- **Output:** the number of connected components [Certain].
- **Edge cases the output must handle:**
  - V = 1;
  - no edges (V components);
  - all connected (1).

**Common wrong turn here:** treating the matrix as directed (it is symmetric).

## 3. Brute force
Transitive closure by Floyd-Warshall, then count vertices that are the smallest index they can reach. Time O(V³), space O(V²) [Certain].

**Common wrong turn here:** counting distinct rows of the closure without the smallest-index rule (works, but compare rows correctly).

## 4. Target complexity
O(V²) [Certain].

**Common wrong turn here:** nothing faster: the matrix has V² entries.

## 5. Redundancy
> The closure computes reachability for every pair, though one traversal per unvisited vertex marks its whole component, and the number of traversals started is the answer.

**Common wrong turn here:** not naming 'one traversal per component'.

## 6. Tool and invariant
> Every vertex marked visited belongs to a component already counted; a traversal from an unvisited vertex marks exactly its component.

**Common wrong turn here:** starting a traversal from visited vertices.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. seen = [False] · V; count = 0.
2. For each unvisited s: count += 1, traverse via the matrix row.
3. Return count.

| Input | Expected | What it catches |
|---|---|---|
| `adj = [[1, 0, 1], [0, 1, 0], [1, 0, 1]]` | `2` | the ordinary case |
| `adj = [[1]]` | `1` | one vertex |
| `adj = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]` | `3` | no edges |
| `adj = [[1, 1], [1, 1]]` | `1` | all connected |

**Common wrong turn here:** no no-edges test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first graph.
- **At step 5:** the real algorithmic difficulty. What does one traversal give you?
- **At step 7:** an implementation problem. Count traversals started.
