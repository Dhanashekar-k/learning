# 1334. Find the City With the Smallest Number of Neighbors at a Threshold Distance: model 7-step loop

[LeetCode 1334](https://leetcode.com/problems/find-the-city-with-the-smallest-number-of-neighbors-at-a-threshold-distance/) · Day 39 · Tools allowed: Days 1 to 39 (Floyd-Warshall all pairs, Day 39; Dijkstra, Day 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 100; undirected weighted edges with weights 1 to 10^4; 1 ≤ distanceThreshold ≤ 10^4 [Likely].
- Floyd-Warshall is O(n^3) = 10^6 [Certain].

**Common wrong turn here:** counting direct neighbours instead of all cities within the threshold distance.

## 2. Contract
- **Input:** n, `edges = [u, v, w]`, `distanceThreshold`.
- **Output:** the city with the fewest other cities reachable at shortest distance ≤ threshold; on ties, the largest city number [Certain].
- **Edge cases the output must handle:**
  - ties (largest index wins);
  - cities reachable only through a multi-edge path;
  - a city with no reachable neighbours.

**Common wrong turn here:** breaking ties by the smallest index.

## 3. Brute force
From every city, run Bellman-Ford relaxation over all edges n − 1 times, then count cities within the threshold. Time O(n^2 · E), space O(n) [Certain].

**Common wrong turn here:** BFS by edge count, which ignores weights.

## 4. Target complexity
O(n^3) or O(n · E log n) [Certain].

**Common wrong turn here:** pruning Dijkstra at the threshold incorrectly (stopping before all nodes within it are settled).

## 5. Redundancy
> Running a separate single-source search from every city recomputes shared sub-paths, though Floyd-Warshall builds all pairs at once by allowing intermediate cities 0..k one at a time.

**Common wrong turn here:** "searches repeat" without naming the all-pairs tool.

## 6. Tool and invariant
> After processing intermediate k, `d[i][j]` is the shortest path from i to j using only cities 0..k as intermediates; `d[i][j] = min(d[i][j], d[i][k] + d[k][j])`.

**Common wrong turn here:** putting the k loop inside the i and j loops.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Initialise d with edge weights, 0 on the diagonal, infinity elsewhere.
2. Floyd-Warshall with k outermost.
3. Count per city; scan cities in order keeping the last one with the smallest count.

| Input | Expected | What it catches |
|---|---|---|
| `n = 4, edges = [[0, 1, 3], [1, 2, 1], [1, 3, 4], [2, 3, 1]], distanceThreshold = 4` | `3` | the ordinary case |
| `n = 5, edges = [[0, 1, 2], [0, 4, 8], [1, 2, 3], [1, 4, 2], [2, 3, 1], [3, 4, 1]], distanceThreshold = 2` | `0` | multi-edge paths |
| `n = 2, edges = [[0, 1, 5]], distanceThreshold = 1` | `1` | tie at zero, largest index |
| `n = 3, edges = [[0, 1, 1]], distanceThreshold = 1` | `2` | isolated city |
| `n = 3, edges = [[0, 1, 1], [1, 2, 1]], distanceThreshold = 1` | `2` | tie between the ends |

**Common wrong turn here:** no tie test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute city 3's reachable set in the first test.
- **At step 5:** the real algorithmic difficulty here is small: n ≤ 100 invites all-pairs shortest paths.
- **At step 7:** an implementation problem. k outermost; ties go to the larger index.
