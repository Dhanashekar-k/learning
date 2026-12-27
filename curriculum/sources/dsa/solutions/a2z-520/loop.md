# Dijkstra's algorithm: model 7-step loop

[Implementing Dijkstra (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/implementing-dijkstra-set-1-adjacency-matrix/1) · Day 25, optional · Tools allowed: Days 1 to 25 (union-find and Dijkstra, Day 25)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: V vertices, undirected edges [u, v, w] with w ≥ 0, source src; return the distance to each vertex, −1 if unreachable; signature `dijkstra(self, V, edges, src)` [Unclear].

## 1. Constraints
- 1 ≤ V ≤ 10^4, edges up to 10^5, weights 0 to 1000 [Unclear].
- Heap Dijkstra is O((V + E) log V); the array version is O(V² + E), better only for dense graphs [Certain].

**Common wrong turn here:** BFS (weights differ).

## 2. Contract
- **Input:** V, `edges`, src.
- **Output:** a list of V distances, −1 when unreachable [Certain].
- **Edge cases the output must handle:**
  - zero-weight edges;
  - unreachable vertices;
  - parallel edges with different weights.

**Common wrong turn here:** treating edges as directed.

## 3. Brute force
Bellman-Ford: relax both directions of every edge, up to V − 1 rounds. Time O(V · E), space O(V) [Certain].

**Common wrong turn here:** relaxing only one direction of an undirected edge.

## 4. Target complexity
O((V + E) log V) [Certain].

**Common wrong turn here:** O(V · E) Bellman-Ford (needed only with negative weights).

## 5. Redundancy
> Bellman-Ford relaxes every edge in every round, though with non-negative weights the closest unsettled vertex is already final, so each vertex's edges need relaxing only once.

**Common wrong turn here:** not naming 'closest unsettled vertex is final'.

## 6. Tool and invariant
> When (d, u) is popped with d == dist[u], no shorter path to u exists, because every other path leaves the settled set through a vertex at distance ≥ d and weights are non-negative.

**Common wrong turn here:** processing stale heap entries (skip when d > dist[u]).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Adjacency lists; dist = ∞ except dist[src] = 0; heap [(0, src)].
2. Pop; skip stale; relax neighbours, pushing improved distances.
3. Replace ∞ with −1.

| Input | Expected | What it catches |
|---|---|---|
| `V = 2, edges = [[0, 1, 9]], src = 0` | `[0, 9]` | one edge |
| `V = 3, edges = [[0, 1, 1], [0, 2, 6], [1, 2, 3]], src = 2` | `[4, 3, 0]` | indirect path is shorter |
| `V = 3, edges = [], src = 0` | `[0, -1, -1]` | unreachable |
| `V = 4, edges = [[0, 1, 5], [1, 2, 1], [0, 2, 10], [2, 3, 2]], src = 0` | `[0, 5, 6, 8]` | chain beats direct edge |

**Common wrong turn here:** no unreachable test.

## If you got stuck
- **At step 3:** a comprehension gap. Run Dijkstra on the second test by hand.
- **At step 5:** the real algorithmic difficulty. Which vertex's distance is certainly final?
- **At step 7:** an implementation problem. Skip stale heap entries.
