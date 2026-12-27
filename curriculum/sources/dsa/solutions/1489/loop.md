# 1489. Find Critical and Pseudo-Critical Edges in Minimum Spanning Tree: model 7-step loop

[LeetCode 1489](https://leetcode.com/problems/find-critical-and-pseudo-critical-edges-in-minimum-spanning-tree/) · Day 40 · Tools allowed: Days 1 to 40 (Kruskal with union-find, Days 25 and 40).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 100; 1 to min(200, n(n − 1)/2) edges, weights 1 to 1000; the graph is connected; no repeated pairs [Likely].
- Re-running Kruskal once or twice per edge is O(E^2 · α(n)) = 4·10^4 union operations [Certain].

**Common wrong turn here:** reading "pseudo-critical" as "in the one MST that Kruskal happened to build".

## 2. Contract
- **Input:** n, `edges[i] = [u, v, w]`.
- **Output:** `[critical, pseudo]`: indices of edges in every MST, and indices of edges in some but not every MST; either list in any order [Certain].
- **Edge cases the output must handle:**
  - all edges of equal weight in a cycle (all pseudo-critical);
  - a tree (every edge critical);
  - an edge whose removal disconnects the graph.

**Common wrong turn here:** treating "removal disconnects" as something other than critical.

## 3. Brute force
Enumerate every set of n − 1 edges, keep the spanning trees, find the minimum weight, and classify each edge by how many minimum trees contain it. Time O(C(E, n − 1) · n), space O(E) [Certain].

**Common wrong turn here:** enumerating all subsets instead of (n − 1)-subsets.

## 4. Target complexity
O(E^2 · α(n)) after one sort [Certain].

**Common wrong turn here:** the weight-group bridge method, which is faster but much harder to get right in an interview.

## 5. Redundancy
> Enumerating spanning trees ignores that two Kruskal runs per edge decide it: excluding the edge raises the MST weight (or disconnects) exactly when it is critical, and forcing it in keeps the minimum weight exactly when it belongs to some MST.

**Common wrong turn here:** "trees are many" without the exclude / force-include tests.

## 6. Tool and invariant
> Let W be the MST weight. Edge e is critical if Kruskal without e gives weight > W or fails to connect; otherwise e is pseudo-critical if Kruskal with e taken first gives weight W.

**Common wrong turn here:** testing force-include before exclude, which labels critical edges pseudo-critical.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort edge indices by weight; `mst(skip, force)` runs Kruskal and returns the weight (or infinity if disconnected).
2. W = mst(None, None).
3. For each e: critical if mst(e, None) > W; else pseudo if mst(None, e) == W.

| Input | Expected | What it catches |
|---|---|---|
| `n = 5, edges = [[0, 1, 1], [1, 2, 1], [2, 3, 2], [0, 3, 2], [0, 4, 3], [3, 4, 3], [1, 4, 6]]` | `[[0, 1], [2, 3, 4, 5]]` | the ordinary case |
| `n = 4, edges = [[0, 1, 1], [1, 2, 1], [2, 3, 1], [0, 3, 1]]` | `[[], [0, 1, 2, 3]]` | equal-weight cycle |
| `n = 2, edges = [[0, 1, 5]]` | `[[0], []]` | single edge |
| `n = 3, edges = [[0, 1, 1], [1, 2, 2], [0, 2, 3]]` | `[[0, 1], []]` | a heavy edge in no MST |
| `n = 3, edges = [[0, 1, 1], [1, 2, 1], [0, 2, 1]]` | `[[], [0, 1, 2]]` | triangle of ties |

**Common wrong turn here:** comparing list order; the checker sorts each list.

## If you got stuck
- **At step 3:** a comprehension gap. Find two different MSTs in the second test.
- **At step 5:** the real algorithmic difficulty. Which Kruskal runs reveal "in every MST" and "in some MST"?
- **At step 7:** an implementation problem. Exclude test first; treat disconnection as infinite weight.
