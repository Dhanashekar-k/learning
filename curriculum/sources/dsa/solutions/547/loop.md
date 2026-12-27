# 547. Number of Provinces: model 7-step loop

[LeetCode 547](https://leetcode.com/problems/number-of-provinces/) · Day 24, core · Tools allowed: Days 1 to 24 (graph DFS on an adjacency matrix, Day 24).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 200; `isConnected` is a symmetric n × n 0/1 matrix with 1s on the diagonal [Likely].
- Reading the matrix is already O(n^2) = 4·10^4; a traversal is O(n^2) too. Transitive closure would be O(n^3) = 8·10^6 [Certain].

**Common wrong turn here:** treating the matrix as a grid of cells (as in islands) instead of as a graph on n cities.

## 2. Contract
- **Input:** `isConnected`.
- **Output:** the number of connected components among the n cities [Certain].
- **Edge cases the output must handle:**
  - one city;
  - no connections (n provinces);
  - indirect connections (a–b and b–c make one province).

**Common wrong turn here:** counting the 1s instead of components.

## 3. Brute force
Floyd–Warshall style transitive closure: for every k, i, j set `reach[i][j]` if `reach[i][k]` and `reach[k][j]`; then count distinct rows. Time O(n^3), space O(n^2) [Certain].

**Common wrong turn here:** only checking direct connections.

## 4. Target complexity
O(n^2) [Certain].

**Common wrong turn here:** building an adjacency list first (fine, but the matrix already is one).

## 5. Redundancy
> The closure computes reachability for every pair, though a traversal from each not-yet-visited city marks its whole province at once, so each city is expanded only once.

**Common wrong turn here:** "closure is cubic" without "one traversal per component".

## 6. Tool and invariant
> For each unvisited city, start a traversal that marks every city reachable through 1-entries; every start opens a new province, and visited cities are never started again.

**Common wrong turn here:** marking cities when popped instead of when pushed, which pushes them repeatedly.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `seen = [False] * n`, `count = 0`.
2. For each unseen i: `count += 1`; DFS marking every j with `isConnected[x][j] == 1`.
3. Return `count`.

| Input | Expected | What it catches |
|---|---|---|
| `isConnected = [[1, 1, 0], [1, 1, 0], [0, 0, 1]]` | `2` | the ordinary case |
| `isConnected = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]` | `3` | no connections |
| `isConnected = [[1]]` | `1` | one city |
| `isConnected = [[1, 1], [1, 1]]` | `1` | two connected cities |
| `isConnected = [[1, 0, 0, 1], [0, 1, 1, 0], [0, 1, 1, 1], [1, 0, 1, 1]]` | `1` | an indirect chain |

**Common wrong turn here:** no indirect-connection test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the cities and edges of the last test.
- **At step 5:** the real algorithmic difficulty here is small: count traversal starts.
- **At step 7:** an implementation problem. Iterate over columns of row x to find neighbours.
