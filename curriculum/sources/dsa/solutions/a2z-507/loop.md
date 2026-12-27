# Shortest path in DAG: model 7-step loop

[Shortest path in Directed Acyclic Graph (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/shortest-path-in-directed-acyclic-graph/1) · Day 24, optional · Tools allowed: Days 1 to 24 (adjacency lists, cycle detection and topological order, Day 24)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: V vertices, E directed weighted edges [u, v, w] with w ≥ 1 forming a DAG; return the shortest distance from vertex 0 to each vertex, −1 if unreachable; signature `shortestPath(self, V, E, edges)` [Unclear].

## 1. Constraints
- 1 ≤ V ≤ 10^5, E up to 2 · 10^5 [Unclear].
- Relaxing in topological order is O(V + E) [Certain].

**Common wrong turn here:** BFS (weights are not all 1).

## 2. Contract
- **Input:** V, E, `edges`.
- **Output:** a list of V distances from 0, −1 when unreachable [Certain].
- **Edge cases the output must handle:**
  - vertex 0 has no outgoing edges;
  - edges among vertices not reachable from 0;
  - a longer path with smaller total weight.

**Common wrong turn here:** returning infinity instead of −1.

## 3. Brute force
Bellman-Ford: relax every edge up to V − 1 rounds. Time O(V · E), space O(V) [Certain].

**Common wrong turn here:** stopping after one round.

## 4. Target complexity
O(V + E) [Certain].

**Common wrong turn here:** O((V + E) log V) with Dijkstra (fine, but slower and needs w ≥ 0).

## 5. Redundancy
> Bellman-Ford relaxes edges again and again in arbitrary order, though in a DAG relaxing each vertex's outgoing edges in topological order finalises every distance after one pass.

**Common wrong turn here:** not naming the topological order.

## 6. Tool and invariant
> When u is processed in topological order, every edge into u has already been relaxed, so dist[u] is final.

**Common wrong turn here:** processing vertices in index order.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Topological order (Kahn).
2. dist[0] = 0; for u in order, if reachable, relax its outgoing edges.
3. Replace infinity with −1.

| Input | Expected | What it catches |
|---|---|---|
| `V = 4, E = 2, edges = [[0, 1, 2], [0, 2, 1]]` | `[0, 2, 1, -1]` | the ordinary case |
| `V = 6, E = 7, edges = [[0, 1, 2], [0, 4, 1], [4, 5, 4], [4, 2, 2], [1, 2, 3], [2, 3, 6], [5, 3, 1]]` | `[0, 2, 3, 6, 1, 5]` | longer path cheaper |
| `V = 1, E = 0, edges = []` | `[0]` | one vertex |
| `V = 3, E = 1, edges = [[1, 2, 5]]` | `[0, -1, -1]` | edge not reachable from 0 |

**Common wrong turn here:** no unreachable-edge test.

## If you got stuck
- **At step 3:** a comprehension gap. Relax the second test in a topological order.
- **At step 5:** the real algorithmic difficulty. Why is one pass enough in a DAG?
- **At step 7:** an implementation problem. Skip vertices with infinite distance.
