# 2101. Detonate the Maximum Bombs: model 7-step loop

[LeetCode 2101](https://leetcode.com/problems/detonate-the-maximum-bombs/) · Day 27, online-assessment style · Best tool: build a directed graph and traverse from each node (Day 24).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 100 bombs `[x, y, r]` with coordinates and radii up to 10^5 [Likely].
- Building the graph is O(n^2) = 10^4 pairs; a traversal from each bomb is O(n^2) each, O(n^3) = 10^6 total: fine. Squared distances reach 2·10^10, so compare integers, not floats [Certain].

**Common wrong turn here:** treating the graph as undirected; bomb A reaching B does not mean B reaches A.

## 2. Contract
- **Input:** `bombs`.
- **Output:** the largest number of bombs detonated by setting off exactly one, where a detonated bomb sets off every bomb whose centre lies within its radius (boundary included), recursively [Certain].
- **Edge cases the output must handle:**
  - one bomb;
  - no bomb reaches another (answer 1);
  - asymmetric reach;
  - centres exactly on the boundary.

**Common wrong turn here:** using union-find, which assumes symmetric connections.

## 3. Brute force
Compute the transitive closure of the reach relation with Floyd–Warshall and take the largest row count. Time O(n^3), space O(n^2) [Certain].

**Common wrong turn here:** computing distances with `sqrt` and floats.

## 4. Target complexity
O(n^3) worst case, typically less (one BFS per bomb on the actual edges) [Certain].

**Common wrong turn here:** looking for something better; n = 100 makes O(n^3) the sensible target.

## 5. Redundancy
> Floyd–Warshall computes every reachability bit through every intermediate bomb, though a BFS from one bomb only explores bombs it actually reaches, so on sparse reach graphs it touches far fewer pairs.

**Common wrong turn here:** claiming a big asymptotic gain; the gain is practical, from following edges only.

## 6. Tool and invariant
> Directed edge i → j when `(xi − xj)^2 + (yi − yj)^2 ≤ ri^2`; a BFS from i marks exactly the bombs detonated by setting off i, and the answer is the largest marked count.

**Common wrong turn here:** testing against `rj` instead of `ri`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build `adj[i]` with the integer test.
2. For each i, BFS from i counting visited bombs.
3. Return the maximum count.

| Input | Expected | What it catches |
|---|---|---|
| `bombs = [[2, 1, 3], [6, 1, 4]]` | `2` | asymmetric reach |
| `bombs = [[1, 1, 5], [10, 10, 5]]` | `1` | no reach |
| `bombs = [[1, 2, 3], [2, 3, 1], [3, 4, 2], [4, 5, 3], [5, 6, 4]]` | `5` | a chain reaction |
| `bombs = [[1, 1, 1]]` | `1` | one bomb |
| `bombs = [[0, 0, 2], [0, 2, 1]]` | `2` | exactly on the boundary |

**Common wrong turn here:** no boundary test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the circles of the first test and see which one covers the other's centre.
- **At step 5:** the real algorithmic difficulty here is small: a directed graph, then a traversal per start.
- **At step 7:** an implementation problem. Integer squared distances; the radius of the source bomb.
