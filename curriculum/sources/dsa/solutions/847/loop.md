# 847. Shortest Path Visiting All Nodes: model 7-step loop

[LeetCode 847](https://leetcode.com/problems/shortest-path-visiting-all-nodes/) · Day 43 · Tools allowed: Days 1 to 43 (BFS over (node, visited-mask) states, Days 23 and 43).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 12; the graph is undirected and connected; revisiting nodes and edges is allowed [Likely].
- States (node, mask) number n · 2^n ≈ 5·10^4; BFS over them is fast [Certain].

**Common wrong turn here:** BFS over nodes alone with a visited set, which forbids the revisits a shortest tour needs.

## 2. Contract
- **Input:** `graph` (adjacency lists).
- **Output:** the length (edges) of the shortest walk that visits every node, starting and ending anywhere [Certain].
- **Edge cases the output must handle:**
  - one node (0);
  - a star (must return through the centre);
  - a path graph.

**Common wrong turn here:** forcing the walk to return to its start.

## 3. Brute force
Compute all-pairs distances; try every visiting order and sum consecutive distances. Time O(n! · n), space O(n^2) [Certain].

**Common wrong turn here:** summing edge counts of a Hamiltonian path that may not exist.

## 4. Target complexity
O(n^2 · 2^n) [Certain].

**Common wrong turn here:** DFS with backtracking over walks.

## 5. Redundancy
> Visiting orders that cover the same set of nodes and end at the same node have identical futures, so a BFS over (current node, set visited) explores each situation once, and the first state with every node visited gives the answer.

**Common wrong turn here:** "orders are many" without the (node, mask) state.

## 6. Tool and invariant
> Multi-source BFS from every (i, {i}) at distance 0; each edge moves to (j, mask | bit j) at distance + 1; the first popped state with a full mask has the minimum walk length.

**Common wrong turn here:** starting from node 0 only.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If n == 1, return 0; queue all (i, 1 << i).
2. BFS with a seen set over (node, mask).
3. Return the distance when a full mask appears.

| Input | Expected | What it catches |
|---|---|---|
| `graph = [[1, 2, 3], [0], [0], [0]]` | `4` | star, revisit the centre |
| `graph = [[1], [0, 2, 4], [1, 3, 4], [2], [1, 2]]` | `4` | the ordinary case |
| `graph = [[]]` | `0` | one node |
| `graph = [[1], [0]]` | `1` | one edge |
| `graph = [[1], [0, 2], [1]]` | `2` | a path, start at an end |

**Common wrong turn here:** no star test.

## If you got stuck
- **At step 3:** a comprehension gap. Walk the star in the first test.
- **At step 5:** the real algorithmic difficulty. What state captures "where I am and what I have seen"?
- **At step 7:** an implementation problem. Start from every node.
