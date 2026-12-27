# 1857. Largest Color Value in a Directed Graph: model 7-step loop

[LeetCode 1857](https://leetcode.com/problems/largest-color-value-in-a-directed-graph/) · Day 40 · Tools allowed: Days 1 to 40 (topological order with per-node DP, Days 24 and 40).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; 0 ≤ m ≤ 10^5 directed edges, self-loops possible; colours are lowercase letters [Likely].
- Paths can be exponentially many; a DP of 26 counts per node in topological order is O(26 (n + m)) [Certain].

**Common wrong turn here:** DFS over all paths.

## 2. Contract
- **Input:** `colors` (one letter per node) and `edges`.
- **Output:** the largest number of nodes of one colour on any path, or −1 if the graph has a cycle [Certain].
- **Edge cases the output must handle:**
  - a self-loop (a cycle);
  - no edges (answer 1);
  - the best colour differs from path to path.

**Common wrong turn here:** tracking only the most frequent colour so far along each path (a different colour can win later).

## 3. Brute force
Detect a cycle with DFS; if none, enumerate every path from every node and count colours. Time exponential, space O(n) [Certain].

**Common wrong turn here:** forgetting self-loops in the cycle check.

## 4. Target complexity
O(26 · (n + m)) [Certain].

**Common wrong turn here:** 26 separate longest-path passes, correct but slower.

## 5. Redundancy
> Enumerating paths recomputes the same prefixes, though for each node and colour the best count over paths ending at that node depends only on its predecessors' best counts, which Kahn's order finalises first; Kahn's algorithm also reveals a cycle when it cannot pop every node.

**Common wrong turn here:** "paths overlap" without a per-colour DP.

## 6. Tool and invariant
> `dp[v][c]` = max count of colour c on a path ending at v; when v is popped, add 1 for its own colour; push `dp[v][c]` into each successor with max; if fewer than n nodes are popped, return −1.

**Common wrong turn here:** adding v's own colour after pushing to successors.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. In-degrees, adjacency, `dp = [[0] · 26 for each node]`.
2. Kahn's order: on pop, increment own colour, update the answer, relax successors.
3. Return the answer, or −1 if not all nodes were popped.

| Input | Expected | What it catches |
|---|---|---|
| `colors = "abaca", edges = [[0, 1], [0, 2], [2, 3], [3, 4]]` | `3` | the ordinary case |
| `colors = "a", edges = [[0, 0]]` | `-1` | self-loop |
| `colors = "a", edges = []` | `1` | one node |
| `colors = "ab", edges = [[0, 1], [1, 0]]` | `-1` | two-node cycle |
| `colors = "aaa", edges = [[0, 1], [1, 2]]` | `3` | one colour along a chain |
| `colors = "abc", edges = [[0, 1], [0, 2]]` | `1` | branching |

**Common wrong turn here:** no self-loop test.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the path 0 → 2 → 3 → 4 in the first test.
- **At step 5:** the real algorithmic difficulty. Why 26 values per node, not one?
- **At step 7:** an implementation problem. Count popped nodes to detect cycles.
