# 1584. Min Cost to Connect All Points: model 7-step loop

[LeetCode 1584](https://leetcode.com/problems/min-cost-to-connect-all-points/) · Day 28, coverage set · Tools allowed: Days 1 to 28 (minimum spanning trees with union-find or a heap, Days 18 and 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 1000 points with coordinates in ±10^6; the cost of an edge is the Manhattan distance [Likely].
- The complete graph has about 5·10^5 edges: Kruskal sorts them in O(n^2 log n); Prim with an array is O(n^2) = 10^6 and needs no edge list [Certain].

**Common wrong turn here:** connecting each point to its nearest neighbour, which can leave several separate groups.

## 2. Contract
- **Input:** `points`.
- **Output:** the minimum total cost to connect all points, i.e. the weight of a minimum spanning tree of the complete graph [Certain].
- **Edge cases the output must handle:**
  - one point (0);
  - two points;
  - collinear points;
  - large coordinates.

**Common wrong turn here:** returning the sum of all nearest-neighbour distances.

## 3. Brute force
Kruskal's algorithm over all n(n − 1)/2 edges: sort them and add each edge that joins two different components. Time O(n^2 log n), space O(n^2) [Certain].

**Common wrong turn here:** forgetting to skip edges inside one component.

## 4. Target complexity
O(n^2) time, O(n) space [Certain].

**Common wrong turn here:** Prim with a heap of all edges, which is O(n^2 log n) and memory heavy.

## 5. Redundancy
> Kruskal materialises and sorts every edge, though Prim only needs, for each unconnected point, its cheapest connection to the growing tree, which one array of n distances maintains.

**Common wrong turn here:** "sorting is slow" without the per-point best-edge array.

## 6. Tool and invariant
> Prim with an array: `dist[v]` is the cheapest edge from v to the current tree; repeatedly add the unconnected point with the smallest `dist` (the cut property makes that edge safe) and lower the other points' `dist` using the new point.

**Common wrong turn here:** updating distances from the starting point only.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dist = [inf] * n`, `dist[0] = 0`, `done = [False] * n`.
2. Repeat n times: pick the unfinished point u with the smallest dist; add `dist[u]`; mark it; lower `dist[v]` for unfinished v.
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `points = [[0, 0], [2, 2], [3, 10], [5, 2], [7, 0]]` | `20` | the ordinary case |
| `points = [[3, 12], [-2, 5], [-4, 1]]` | `18` | negative coordinates |
| `points = [[0, 0]]` | `0` | one point |
| `points = [[0, 0], [1, 1], [1, 0], [-1, 1]]` | `4` | a small cluster |
| `points = [[-1000000, -1000000], [1000000, 1000000]]` | `4000000` | extreme coordinates |

**Common wrong turn here:** no single-point test.

## If you got stuck
- **At step 3:** a comprehension gap. Connect the first test greedily by hand and check the total.
- **At step 5:** the real algorithmic difficulty. On a dense graph, keep one best edge per point instead of all edges.
- **At step 7:** an implementation problem. Update every unfinished point after each addition.
