# 785. Is Graph Bipartite?: model 7-step loop

[LeetCode 785](https://leetcode.com/problems/is-graph-bipartite/) · Day 29 (graph review) · Tools allowed: Days 1 to 29 (BFS, Day 23; union-find, Day 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 100; `graph[u]` lists u's neighbours; the graph is undirected, with no self-loops or parallel edges, and may be disconnected [Likely].
- 2^n colourings is hopeless; one BFS 2-colouring is O(n + E) [Certain].

**Common wrong turn here:** starting the colouring only from node 0, which misses other components.

## 2. Contract
- **Input:** `graph`, an adjacency list.
- **Output:** `True` if the nodes can be split into two sets with every edge between the sets [Certain].
- **Edge cases the output must handle:**
  - isolated nodes;
  - several components, only one with an odd cycle;
  - a single node.

**Common wrong turn here:** returning False for a graph with no edges.

## 3. Brute force
Try all 2^n colourings and check every edge. Time O(2^n · (n + E)), space O(n) [Certain].

**Common wrong turn here:** reading n ≤ 100 as small; 2^100 colourings is about 10^30.

## 4. Target complexity
O(n + E) [Certain].

**Common wrong turn here:** looking for odd cycles explicitly.

## 5. Redundancy
> Trying every colouring ignores that in a connected component one node's colour forces all the others, so a single propagation per component either succeeds or finds a conflict.

**Common wrong turn here:** "colourings are many" without the forcing argument.

## 6. Tool and invariant
> BFS from each uncoloured node: give it colour 0 and each newly reached neighbour the opposite colour of its discoverer; the graph is bipartite exactly when no edge joins two nodes of the same colour.

**Common wrong turn here:** recolouring an already coloured neighbour instead of checking it.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `color = [−1] · n`.
2. For each uncoloured node: colour 0, BFS; for each neighbour, colour it opposite if uncoloured, else return False on equal colours.
3. Return True.

| Input | Expected | What it catches |
|---|---|---|
| `graph = [[1, 2, 3], [0, 2], [0, 1, 3], [0, 2]]` | `False` | a triangle |
| `graph = [[1, 3], [0, 2], [1, 3], [0, 2]]` | `True` | an even cycle |
| `graph = [[]]` | `True` | one node |
| `graph = [[], [2, 3], [1, 3], [1, 2]]` | `False` | odd cycle away from node 0 |
| `graph = [[1], [0], [3], [2]]` | `True` | two components |

**Common wrong turn here:** no odd cycle outside node 0's component.

## If you got stuck
- **At step 3:** a comprehension gap. Try to 2-colour a triangle.
- **At step 5:** the real algorithmic difficulty here is small: colours are forced inside a component.
- **At step 7:** an implementation problem. Loop over all nodes as BFS starts.
