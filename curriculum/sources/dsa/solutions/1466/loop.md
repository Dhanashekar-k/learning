# 1466. Reorder Routes to Make All Paths Lead to the City Zero: model 7-step loop

[LeetCode 1466](https://leetcode.com/problems/reorder-routes-to-make-all-paths-lead-to-the-city-zero/) · Day 24, core · Tools allowed: Days 1 to 24 (graph traversal with edge directions, Day 24).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 5·10^4 cities; n − 1 directed roads whose undirected version is a tree [Likely].
- Testing each road separately with a traversal is O(n^2) = 2.5·10^9: too slow. One traversal from city 0 is O(n) [Certain].

**Common wrong turn here:** BFS following only the given directions, which cannot reach most cities.

## 2. Contract
- **Input:** n and `connections`, each `[a, b]` a road from a to b.
- **Output:** the minimum number of roads to reverse so that every city can reach city 0 [Certain].
- **Edge cases the output must handle:**
  - all roads already point towards 0 (0);
  - all roads point away (n − 1);
  - two cities.

**Common wrong turn here:** counting roads that point towards 0.

## 3. Brute force
For each road a → b, delete it and check by traversal whether 0 is on a's side; if it is not (0 is on b's side) the road already points towards 0, otherwise it must be reversed. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** treating the graph as directed in this check.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** computing all-pairs paths.

## 5. Redundancy
> The brute force re-traverses the tree for every road, though a single traversal from 0 over the undirected tree meets every road once, moving away from 0, and a road that the traversal uses in its original direction points away from 0 and must be reversed.

**Common wrong turn here:** "traversals repeat" without the single traversal from 0.

## 6. Tool and invariant
> Store each road twice: `(b, cost 1)` in a's list (original direction, away from 0 if used from a) and `(a, cost 0)` in b's list; a traversal from 0 adds the cost of every edge it uses, which counts exactly the roads pointing away from 0.

**Common wrong turn here:** assigning the costs the other way round.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For `[a, b]`: `adj[a].append((b, 1))`, `adj[b].append((a, 0))`.
2. Traverse from 0 with a visited array; for each unvisited neighbour add its cost and push it.
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `n = 6, connections = [[0, 1], [1, 3], [2, 3], [4, 0], [4, 5]]` | `3` | the ordinary case |
| `n = 5, connections = [[1, 0], [1, 2], [3, 2], [3, 4]]` | `2` | mixed directions |
| `n = 3, connections = [[1, 0], [2, 0]]` | `0` | already correct |
| `n = 2, connections = [[0, 1]]` | `1` | two cities |
| `n = 4, connections = [[0, 1], [1, 2], [2, 3]]` | `3` | everything away from 0 |

**Common wrong turn here:** no test where every road points away.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test and mark which roads point away from 0.
- **At step 5:** the real algorithmic difficulty. Walk outward from 0 on the undirected tree; every road you traverse "forwards" is wrong.
- **At step 7:** an implementation problem. Cost 1 on the original direction, 0 on the reverse.
