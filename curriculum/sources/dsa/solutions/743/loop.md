# 743. Network Delay Time: model 7-step loop

[LeetCode 743](https://leetcode.com/problems/network-delay-time/) · Day 25, core · Tools allowed: Days 1 to 25 (Dijkstra's algorithm, Day 25; heaps, Day 18).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 100 nodes, up to 6000 directed edges with weights 0 to 100 [Likely].
- Bellman-Ford is O(V·E) = 6·10^5: passes. Dijkstra with a heap is O(E log V). Weights are non-negative, which Dijkstra needs [Certain].

**Common wrong turn here:** BFS by edge count, which ignores weights.

## 2. Contract
- **Input:** `times` (`[u, v, w]` edges), n, and source k.
- **Output:** the time for a signal from k to reach all nodes (the largest shortest-path distance), or −1 if some node is unreachable [Certain].
- **Edge cases the output must handle:**
  - an unreachable node;
  - a single node (0);
  - a longer path cheaper than a direct edge;
  - zero-weight edges.

**Common wrong turn here:** returning the sum of distances.

## 3. Brute force
Bellman-Ford: start with 0 at k and relax every edge n − 1 times. Time O(V·E), space O(V) [Certain].

**Common wrong turn here:** relaxing only once.

## 4. Target complexity
O(E log V) [Certain].

**Common wrong turn here:** Floyd–Warshall (O(V^3)), more than needed for one source.

## 5. Redundancy
> Bellman-Ford relaxes every edge in every round, though with non-negative weights the unsettled node with the smallest tentative distance is already final, so each node's edges need relaxing only once, when it is settled.

**Common wrong turn here:** "rounds repeat" without the greedy settle order.

## 6. Tool and invariant
> Dijkstra: a min-heap of `(distance, node)`; pop the smallest, skip it if already settled, otherwise settle it and relax its outgoing edges; with non-negative weights each node's first pop is its true distance.

**Common wrong turn here:** not skipping stale heap entries, which relaxes edges from outdated distances (still correct, but slower).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Adjacency lists; `dist = {}`; heap `[(0, k)]`.
2. Pop `(d, u)`; if u settled, continue; set `dist[u] = d`; push `(d + w, v)` for unsettled v.
3. Return `max(dist.values())` if all n are settled, else −1.

| Input | Expected | What it catches |
|---|---|---|
| `times = [[2, 1, 1], [2, 3, 1], [3, 4, 1]], n = 4, k = 2` | `2` | the ordinary case |
| `times = [[1, 2, 1]], n = 2, k = 1` | `1` | one edge |
| `times = [[1, 2, 1]], n = 2, k = 2` | `-1` | direction matters |
| `times = [], n = 1, k = 1` | `0` | one node |
| `times = [[1, 2, 5], [1, 3, 1], [3, 2, 1]], n = 3, k = 1` | `2` | a cheaper indirect path |

**Common wrong turn here:** no unreachable-node test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute shortest times by hand for the last test.
- **At step 5:** the real algorithmic difficulty. Non-negative weights make the closest unsettled node final.
- **At step 7:** an implementation problem. Skip settled nodes on pop; check that all n were reached.
