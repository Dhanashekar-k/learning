# 1786. Number of Restricted Paths From First to Last Node: model 7-step loop

[LeetCode 1786](https://leetcode.com/problems/number-of-restricted-paths-from-first-to-last-node/) · Day 39, optional · Tools allowed: Days 1 to 39 (shortest paths beyond Dijkstra, Day 39)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 2 · 10^4, edges up to 4 · 10^4, connected, at most one edge per pair [Likely].
- Dijkstra plus a DP in distance order: O(E log V) [Certain].

**Common wrong turn here:** counting shortest paths (restricted paths need not be shortest).

## 2. Contract
- **Input:** n, `edges` [u, v, w] (1-indexed, undirected).
- **Output:** the number of paths from 1 to n along which distanceToLastNode strictly decreases, mod 10^9 + 7 [Certain].
- **Edge cases the output must handle:**
  - n = 2;
  - ties in distance (an edge between equal distances is unusable);
  - several parallel routes.

**Common wrong turn here:** computing distances from node 1 instead of node n.

## 3. Brute force
All-pairs distances by Floyd-Warshall, then DFS from 1 along strictly decreasing distance (no cycles possible). Time O(n³ + number of paths), space O(n²) [Certain].

**Common wrong turn here:** allowing non-strict decreases (that can loop).

## 4. Target complexity
O(E log V) [Certain].

**Common wrong turn here:** nothing much faster.

## 5. Redundancy
> The DFS re-counts the same suffix paths from a node many times, though the restricted paths from u depend only on u, and processing nodes in increasing distance from n makes every successor ready first.

**Common wrong turn here:** not naming the distance order as a topological order.

## 6. Tool and invariant
> ways[u] = Σ ways[v] over neighbours with dist[v] < dist[u]; nodes are processed in increasing dist, so all such v are final.

**Common wrong turn here:** processing in decreasing distance.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Dijkstra from n.
2. Sort nodes by dist; ways[n] = 1.
3. Accumulate ways in order; return ways[1].

| Input | Expected | What it catches |
|---|---|---|
| `n = 5, edges = [[1, 2, 3], [1, 3, 3], [2, 3, 1], [1, 4, 2], [5, 2, 2], [3, 5, 1], [5, 4, 10]]` | `3` | the ordinary case |
| `n = 7, edges = [[1, 3, 1], [4, 1, 2], [7, 3, 4], [2, 5, 3], [5, 6, 1], [6, 7, 2], [7, 5, 3], [2, 6, 4]]` | `1` | one path |
| `n = 2, edges = [[1, 2, 5]]` | `1` | two nodes |
| `n = 3, edges = [[1, 2, 1], [2, 3, 1], [1, 3, 2]]` | `2` | two routes |

**Common wrong turn here:** no two-node test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute distances to node 5 in the first test.
- **At step 5:** the real algorithmic difficulty. Which edges can a restricted path use?
- **At step 7:** an implementation problem. Process nodes by increasing distance.
