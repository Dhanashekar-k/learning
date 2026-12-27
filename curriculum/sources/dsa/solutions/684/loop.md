# 684. Redundant Connection: model 7-step loop

[LeetCode 684](https://leetcode.com/problems/redundant-connection/) · Day 25, core · Tools allowed: Days 1 to 25 (union-find, Day 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n from 3 to 1000 vertices labelled 1..n and exactly n undirected edges: a tree plus one extra edge [Likely].
- Removing each edge and testing connectivity is O(n^2) = 10^6: passes, but union-find is O(n·α(n)) [Certain].

**Common wrong turn here:** returning the first edge of the cycle instead of the last one in input order.

## 2. Contract
- **Input:** `edges`.
- **Output:** an edge whose removal leaves a tree; if several qualify, the one that appears last in the input [Certain].
- **Edge cases the output must handle:**
  - the cycle is a triangle;
  - the cycle does not include vertex 1;
  - extra tree branches hanging off the cycle.

**Common wrong turn here:** returning any cycle edge.

## 3. Brute force
For each edge from last to first, remove it and check whether the remaining n − 1 edges connect all vertices; return the first that does. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** checking acyclicity without connectivity.

## 4. Target complexity
O(n·α(n)) [Certain].

**Common wrong turn here:** finding the cycle with DFS and then sorting its edges by input position (works, more code).

## 5. Redundancy
> The brute force rebuilds connectivity once per candidate edge, though adding edges in input order, the first edge whose two ends are already connected is exactly the one that closes the cycle, and every other cycle edge came before it.

**Common wrong turn here:** "connectivity is rechecked" without the incremental view.

## 6. Tool and invariant
> Union-find over vertices: process edges in order; if `find(a) == find(b)`, this edge closes the only cycle and, being the latest of its cycle edges, is the answer; otherwise union them.

**Common wrong turn here:** using union without path compression or union by size on adversarial chains (still passes here, but say it).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `parent = list(range(n + 1))`.
2. For each `[a, b]`: if `find(a) == find(b)`, return `[a, b]`; else union.
3. (Never reached for valid input.)

| Input | Expected | What it catches |
|---|---|---|
| `edges = [[1, 2], [1, 3], [2, 3]]` | `[2, 3]` | a triangle |
| `edges = [[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]]` | `[1, 4]` | a branch after the cycle |
| `edges = [[3, 4], [1, 2], [2, 4], [3, 5], [2, 5]]` | `[2, 5]` | a cycle not through vertex 1 |
| `edges = [[1, 4], [3, 4], [1, 3], [1, 2], [4, 5]]` | `[1, 3]` | the cycle closes early |
| `edges = [[1, 2], [2, 3], [1, 3]]` | `[1, 3]` | the last edge closes it |

**Common wrong turn here:** no test where the closing edge is not the last input edge.

## If you got stuck
- **At step 3:** a comprehension gap. Add the edges of the second test one by one and see which one makes a loop.
- **At step 5:** the real algorithmic difficulty. Process in input order; the first "already connected" edge is the answer.
- **At step 7:** an implementation problem. Vertices are 1-based; size the parent array n + 1.
