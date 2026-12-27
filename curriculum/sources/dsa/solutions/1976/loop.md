# 1976. Number of Ways to Arrive at Destination: model 7-step loop

[LeetCode 1976](https://leetcode.com/problems/number-of-ways-to-arrive-at-destination/) · Day 39 · Tools allowed: Days 1 to 39 (Dijkstra with path counting, Day 39).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 200; up to n(n − 1)/2 roads with times from 1 to 10^9; the graph is connected; answer modulo 10^9 + 7 [Likely].
- Enumerating paths is exponential; Dijkstra with counts is O(E log n) [Certain].

**Common wrong turn here:** taking distances modulo 10^9 + 7 (only the counts are reduced).

## 2. Contract
- **Input:** n, `roads = [u, v, time]` (undirected).
- **Output:** the number of distinct shortest-time paths from 0 to n − 1, modulo 10^9 + 7 [Certain].
- **Edge cases the output must handle:**
  - n = 1 (one empty path);
  - several shortest paths through different intermediates;
  - a direct road that is longer than a detour.

**Common wrong turn here:** counting all paths, not only shortest ones.

## 3. Brute force
DFS over all simple paths from 0 to n − 1, tracking the minimum total time and how many paths achieve it. Time exponential, space O(n) [Certain].

**Common wrong turn here:** allowing revisits, which loops forever.

## 4. Target complexity
O(E log n) [Certain].

**Common wrong turn here:** Floyd-Warshall with counts, O(n^3), workable but heavier.

## 5. Redundancy
> Enumerating paths repeats every shared prefix, though the number of shortest paths into a node is the sum of the counts of its predecessors on shortest paths, and Dijkstra settles predecessors before the node.

**Common wrong turn here:** "paths overlap" without the predecessor-sum rule.

## 6. Tool and invariant
> During Dijkstra, when `d[u] + w < d[v]`, set `ways[v] = ways[u]`; when `d[u] + w == d[v]`, add `ways[u]` to `ways[v]`; because u is popped with its final distance and final count, every shortest predecessor contributes exactly once.

**Common wrong turn here:** processing stale heap entries, which adds counts twice.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Adjacency lists; `d = [inf] · n`, `d[0] = 0`, `ways[0] = 1`.
2. Dijkstra; skip stale pops; relax with the two rules above.
3. Return `ways[n − 1] % M`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 7, roads = [[0, 6, 7], [0, 1, 2], [1, 2, 3], [1, 3, 3], [6, 3, 3], [3, 5, 1], [6, 5, 1], [2, 5, 1], [0, 4, 5], [4, 6, 2]]` | `4` | the ordinary case |
| `n = 2, roads = [[1, 0, 10]]` | `1` | one road |
| `n = 1, roads = []` | `1` | already there |
| `n = 4, roads = [[0, 1, 1], [1, 3, 1], [0, 2, 1], [2, 3, 1]]` | `2` | two equal routes |
| `n = 3, roads = [[0, 1, 1], [1, 2, 1], [0, 2, 3]]` | `1` | the direct road is longer |

**Common wrong turn here:** no n = 1 test.

## If you got stuck
- **At step 3:** a comprehension gap. List the four shortest paths in the first test.
- **At step 5:** the real algorithmic difficulty. How do counts flow along tight edges?
- **At step 7:** an implementation problem. Reset the count on a strictly shorter distance; skip stale entries.
