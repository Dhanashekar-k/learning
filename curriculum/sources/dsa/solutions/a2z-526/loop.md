# Print Shortest Path: model 7-step loop

[Print Shortest Path (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/shortest-path-in-undirected-graph-having-unit-distance/1) · Day 25, optional · Tools allowed: Days 1 to 25 (union-find and Dijkstra, Day 25)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

The linked page's address names the unit-distance problem (not opened) [Likely]; the definition used here follows the item's title, the weighted version: vertices 1..n, undirected edges [u, v, w] with w ≥ 1, return [total weight, 1, ..., n] for a shortest path from 1 to n, or [−1] if n is unreachable; signature `shortestPath(self, n, edges)` [Unclear]. Any shortest path is accepted.

## 1. Constraints
- 1 ≤ n ≤ 10^5, edges up to 10^5 [Unclear].
- Dijkstra with a parent array, O((n + m) log n) [Certain].

**Common wrong turn here:** rebuilding the path by searching again after the distances are known.

## 2. Contract
- **Input:** n, `edges`.
- **Output:** [weight, path...] or [−1] [Certain].
- **Edge cases the output must handle:**
  - n = 1 ([0, 1]);
  - n unreachable ([−1]);
  - parallel edges (use the lighter one).

**Common wrong turn here:** printing the path backward.

## 3. Brute force
Enumerate every simple path from 1 to n by DFS and keep the lightest. Time O(n!) in the worst case, space O(n) [Certain].

**Common wrong turn here:** allowing revisits, which never ends on a cycle.

## 4. Target complexity
O((n + m) log n) [Certain].

**Common wrong turn here:** nothing faster for general weights without extra structure.

## 5. Redundancy
> Enumerating paths revisits the same prefixes again and again, though Dijkstra settles each vertex once and the edge that last improved a vertex is the final step of one of its shortest paths.

**Common wrong turn here:** not naming the parent pointer.

## 6. Tool and invariant
> Whenever dist[v] improves through u, set par[v] = u; when dist[v] is final, following par from v back to 1 traces a path of exactly dist[v].

**Common wrong turn here:** setting par only when a vertex is popped.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Dijkstra from 1 with par[] updated on every improvement.
2. If dist[n] is infinite, return [−1].
3. Walk par from n to 1, reverse, prepend dist[n].

| Input | Expected | What it catches |
|---|---|---|
| `n = 5, edges = [[1, 2, 2], [2, 5, 5], [2, 3, 4], [1, 4, 1], [4, 3, 3], [3, 5, 1]]` | `[5, 1, 4, 3, 5]` | the ordinary case |
| `n = 2, edges = []` | `[-1]` | unreachable |
| `n = 2, edges = [[1, 2, 7]]` | `[7, 1, 2]` | one edge |
| `n = 3, edges = [[1, 2, 1], [2, 3, 1], [1, 3, 5]]` | `[2, 1, 2, 3]` | two hops beat one |

**Common wrong turn here:** no unreachable test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the shortest path of the first test by hand.
- **At step 5:** the real algorithmic difficulty. Which edge last improved each vertex?
- **At step 7:** an implementation problem. Reverse the walked path.
