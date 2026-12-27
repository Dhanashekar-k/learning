# Find the MST weight: model 7-step loop

[Find the MST weight (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/find-the-mst-weight?category=minimum-spanning-tree&source=strivers-a2z-dsa-sheet) · Day 40, optional · Tools allowed: Days 1 to 40 (spanning trees, bridges and ordering, Day 40)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: a connected undirected graph with V vertices and edges [u, v, w]; return the minimum spanning tree's total weight; signature `spanningTree(self, V, edges)` [Unclear].

## 1. Constraints
- 1 ≤ V ≤ 1000, E ≤ V(V − 1)/2 [Unclear].
- Kruskal O(E log E) or Prim O(E log V) [Certain].

**Common wrong turn here:** taking the V − 1 lightest edges (they may form a cycle).

## 2. Contract
- **Input:** V, `edges`.
- **Output:** the MST weight [Certain].
- **Edge cases the output must handle:**
  - V = 1 (0);
  - parallel edges;
  - equal weights.

**Common wrong turn here:** returning the edge list instead of the weight.

## 3. Brute force
Try every set of V − 1 edges and keep the lightest that connects all vertices. Time O(C(E, V − 1) · V), space O(V) [Certain].

**Common wrong turn here:** accepting V − 1 edges with a cycle.

## 4. Target complexity
O(E log E) [Certain].

**Common wrong turn here:** nothing faster in this setting.

## 5. Redundancy
> Checking edge sets blindly ignores the cut property: the lightest edge crossing any cut belongs to some MST, so edges can be accepted greedily.

**Common wrong turn here:** not naming the cut property.

## 6. Tool and invariant
> Kruskal: edges in increasing weight; accept an edge when its endpoints are in different union-find components; the accepted set stays inside some MST.

**Common wrong turn here:** sorting by weight descending.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort edges by weight.
2. Union-find; add weight when an edge joins two components.
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `V = 3, edges = [[0, 1, 5], [1, 2, 3], [0, 2, 1]]` | `4` | the ordinary case |
| `V = 2, edges = [[0, 1, 5]]` | `5` | one edge |
| `V = 1, edges = []` | `0` | one vertex |
| `V = 4, edges = [[0, 1, 1], [1, 2, 2], [2, 3, 3], [0, 3, 4], [0, 2, 5]]` | `6` | skip the cycle edges |

**Common wrong turn here:** no one-vertex test.

## If you got stuck
- **At step 3:** a comprehension gap. Run Kruskal on the last test.
- **At step 5:** the real algorithmic difficulty. Which edge is safe to take first?
- **At step 7:** an implementation problem. Skip edges inside a component.
