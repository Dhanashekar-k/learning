# 261. Graph Valid Tree: model 7-step loop

[LeetCode 261](https://leetcode.com/problems/graph-valid-tree/) (Premium) · Day 28, coverage set · Tools allowed: Days 1 to 28 (union-find, Day 25; DFS, Day 24).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 2000 nodes; up to 5000 edges, no duplicates or self-loops [Likely].
- O(n + E) is easy; the question is which properties to check [Certain].

**Common wrong turn here:** checking only for cycles, which accepts a disconnected forest.

## 2. Contract
- **Input:** n and `edges`.
- **Output:** `True` if the edges form a tree on all n nodes (connected and acyclic) [Certain].
- **Edge cases the output must handle:**
  - one node with no edges (True);
  - two nodes with no edges (False, disconnected);
  - n − 1 edges that contain a cycle (then some node is disconnected).

**Common wrong turn here:** checking only that there are n − 1 edges.

## 3. Brute force
Require exactly n − 1 edges, then check connectivity by repeated edge scans growing the reached set from node 0. Time O(n·E), space O(n) [Certain].

**Common wrong turn here:** forgetting the edge count, so a connected graph with a cycle passes.

## 4. Target complexity
O(n + E) [Certain].

**Common wrong turn here:** a DFS per node.

## 5. Redundancy
> The repeated scans re-read settled edges, though with exactly n − 1 edges, a single union-find pass that never finds an edge inside one component already proves the graph is acyclic, hence a tree.

**Common wrong turn here:** "scans repeat" without the n − 1 edge fact.

## 6. Tool and invariant
> A graph on n nodes is a tree exactly when it has n − 1 edges and no cycle; check the count, then union the edges, failing if an edge joins two nodes that are already connected.

**Common wrong turn here:** forgetting that n − 1 edges plus acyclic implies connected (so no separate connectivity check is needed).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `len(edges) != n − 1`, return False.
2. Union-find over the edges; if an edge's ends share a root, return False.
3. Return True.

| Input | Expected | What it catches |
|---|---|---|
| `n = 5, edges = [[0, 1], [0, 2], [0, 3], [1, 4]]` | `True` | the ordinary tree |
| `n = 5, edges = [[0, 1], [1, 2], [2, 3], [1, 3], [1, 4]]` | `False` | a cycle |
| `n = 1, edges = []` | `True` | one node |
| `n = 2, edges = []` | `False` | disconnected |
| `n = 4, edges = [[0, 1], [2, 3], [1, 2]]` | `True` | a path given out of order |
| `n = 3, edges = [[0, 1], [1, 2], [2, 0]]` | `False` | too many edges |

**Common wrong turn here:** no disconnected-forest test.

## If you got stuck
- **At step 3:** a comprehension gap. Recall the definition of a tree in terms of edges and connectivity.
- **At step 5:** the real algorithmic difficulty here is small: any two of "n − 1 edges", "connected", "acyclic" imply the third.
- **At step 7:** an implementation problem. Check the edge count first.
