# Shortest path in undirected graph with unit weights: model 7-step loop

[Shortest path in undirected graph with unit weights (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/shortest-path-in-undirected-graph-with-unit-weights?category=hard-problems&source=strivers-a2z-dsa-sheet) · Day 23, optional · Tools allowed: Days 1 to 23 (BFS shortest paths, Day 23)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: n vertices, undirected edge list, source src; return the distance to every vertex, −1 if unreachable; signature `shortestPath(self, n, edges, src)` [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^5, edges up to 2 · 10^5 [Unclear].
- BFS is O(n + m) [Certain].

**Common wrong turn here:** Dijkstra with a heap (correct but an unnecessary log factor).

## 2. Contract
- **Input:** n, `edges`, src.
- **Output:** a list of n distances, −1 when unreachable [Certain].
- **Edge cases the output must handle:**
  - isolated source;
  - disconnected graph;
  - parallel edges.

**Common wrong turn here:** using infinity instead of −1 in the output.

## 3. Brute force
Bellman-Ford relaxation over all edges, up to n − 1 rounds. Time O(n · m), space O(n) [Certain].

**Common wrong turn here:** relaxing each undirected edge in one direction only.

## 4. Target complexity
O(n + m) [Certain].

**Common wrong turn here:** O((n + m) log n) with Dijkstra.

## 5. Redundancy
> Bellman-Ford rescans every edge each round, though with unit weights BFS settles each vertex the first time it is reached, so every edge is scanned once.

**Common wrong turn here:** not naming unit weights as the reason.

## 6. Tool and invariant
> The BFS queue holds vertices in nondecreasing distance, so the first assignment to dist[v] is its shortest distance.

**Common wrong turn here:** updating dist[v] again when a later path reaches v.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Adjacency lists; dist = [−1] · n; dist[src] = 0.
2. BFS from src, setting dist on first discovery.
3. Return dist.

| Input | Expected | What it catches |
|---|---|---|
| `n = 4, edges = [[0, 1], [1, 2], [0, 3], [3, 2]], src = 0` | `[0, 1, 2, 1]` | the ordinary case |
| `n = 3, edges = [], src = 1` | `[-1, 0, -1]` | isolated source |
| `n = 1, edges = [], src = 0` | `[0]` | one vertex |
| `n = 5, edges = [[0, 1], [1, 2], [2, 3], [3, 4], [0, 4]], src = 0` | `[0, 1, 2, 2, 1]` | cycle |

**Common wrong turn here:** no isolated-source test.

## If you got stuck
- **At step 3:** a comprehension gap. Run BFS on the first test by hand.
- **At step 5:** the real algorithmic difficulty. Why is the first discovery the shortest?
- **At step 7:** an implementation problem. Write −1 for unreachable vertices.
