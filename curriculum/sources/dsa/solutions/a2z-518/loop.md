# Bellman ford algorithm: model 7-step loop

[Distance from the Source (Bellman-Ford Algorithm) (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/distance-from-the-source-bellman-ford-algorithm/1) · Day 39, optional · Tools allowed: Days 1 to 39 (shortest paths beyond Dijkstra, Day 39)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: V vertices, directed edges [u, v, w] (weights may be negative), source src; return distances with 10^8 for unreachable vertices, or [−1] if a negative cycle is reachable from src; signature `bellmanFord(self, V, edges, src)` [Unclear].

## 1. Constraints
- 1 ≤ V ≤ 500, edges ≤ V(V − 1) [Unclear].
- Bellman-Ford is O(V · E) [Certain].

**Common wrong turn here:** Dijkstra (negative edges break it).

## 2. Contract
- **Input:** V, `edges`, src.
- **Output:** the distance list, or [−1] [Certain].
- **Edge cases the output must handle:**
  - negative edge without a cycle;
  - negative cycle not reachable from src (ignored here);
  - unreachable vertices (10^8).

**Common wrong turn here:** reporting a negative cycle that src cannot reach.

## 3. Brute force
Floyd-Warshall for all pairs; a negative cycle is reachable when some vertex k reachable from src has d[k][k] < 0. Time O(V³), space O(V²) [Certain].

**Common wrong turn here:** checking d[src][src] only.

## 4. Target complexity
O(V · E) [Certain].

**Common wrong turn here:** nothing faster for general negative weights.

## 5. Redundancy
> Floyd-Warshall computes every pair though only paths from src matter; relaxing all edges V − 1 times settles every shortest path from src, which has at most V − 1 edges.

**Common wrong turn here:** not naming the V − 1 edge bound.

## 6. Tool and invariant
> After k rounds, dist[v] ≤ the weight of the best path from src to v with at most k edges; if a V-th round still improves something, a reachable negative cycle exists.

**Common wrong turn here:** relaxing from unreachable vertices (10^8 + negative weight looks like progress).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. dist = 10^8 except src = 0.
2. V − 1 rounds of relaxation (skip unreachable u); stop early if nothing changes.
3. One more round: any improvement → [−1].

| Input | Expected | What it catches |
|---|---|---|
| `V = 2, edges = [[0, 1, 9]], src = 0` | `[0, 9]` | one edge |
| `V = 3, edges = [[0, 1, 5], [1, 0, 3], [1, 2, -1], [2, 0, 1]], src = 2` | `[1, 6, 0]` | negative edge |
| `V = 3, edges = [[0, 1, 1], [1, 2, -1], [2, 0, -1]], src = 0` | `[-1]` | negative cycle |
| `V = 3, edges = [], src = 1` | `[100000000, 0, 100000000]` | unreachable |

**Common wrong turn here:** no negative-cycle test.

## If you got stuck
- **At step 3:** a comprehension gap. Relax the second test round by round.
- **At step 5:** the real algorithmic difficulty. How many edges can a shortest path have?
- **At step 7:** an implementation problem. Use one extra round to detect cycles.
