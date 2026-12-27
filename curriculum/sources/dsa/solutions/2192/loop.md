# 2192. All Ancestors of a Node in a Directed Acyclic Graph: model 7-step loop

[LeetCode 2192](https://leetcode.com/problems/all-ancestors-of-a-node-in-a-directed-acyclic-graph/) · Test 4, cold · Best tool: one traversal per source node (Day 24), or topological order with bitsets (Day 24 and Day 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 1000 nodes; up to 2000 directed edges, no duplicates; the graph is acyclic [Likely].
- The output alone can hold about n^2/2 = 5·10^5 numbers (a chain), so Θ(n^2) is a lower bound; O(n·(n + E)) = 3·10^6 is the target [Certain].

**Common wrong turn here:** merging ancestor lists along every edge without removing duplicates, which blows up on graphs with many paths.

## 2. Contract
- **Input:** n and `edges` with `[from, to]`.
- **Output:** a list whose i-th entry is the ancestors of node i (nodes with a path to i), in increasing order [Certain].
- **Edge cases the output must handle:**
  - nodes with no incoming edges (empty list);
  - an ancestor reachable along several paths (listed once);
  - edges given with a larger source than target (order must still be increasing).

**Common wrong turn here:** listing only direct parents.

## 3. Brute force
Start each node's set with its direct parents; repeatedly, for every edge u → v, add u's set to v's set, until nothing changes; sort. Time O(n · E · n) worst case, space O(n^2) [Certain].

**Common wrong turn here:** one pass over the edges in input order, which misses ancestors whose edges appear later.

## 4. Target complexity
O(n·(n + E)) [Certain].

**Common wrong turn here:** hoping for O(n + E), which the output size rules out.

## 5. Redundancy
> The repeated merging copies sets back and forth until they stabilise, though a single traversal from each source s reaches exactly the nodes that have s as an ancestor, so each node-source pair is decided once.

**Common wrong turn here:** "merges repeat" without turning the question around (descendants of s instead of ancestors of v).

## 6. Tool and invariant
> Run a DFS from each source s in increasing order and append s to the list of every node it reaches; because sources are processed in increasing order, every list is built already sorted, and a fresh visited set per source prevents duplicates.

**Common wrong turn here:** sharing one visited set across sources.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build the forward adjacency list.
2. For s = 0 .. n − 1: DFS from s with a fresh visited set; append s to `ans[v]` for each reached v ≠ s.
3. Return `ans`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 8, edges = [[0, 3], [0, 4], [1, 3], [2, 4], [2, 7], [3, 5], [3, 6], [3, 7], [4, 6]]` | `[[], [], [], [0, 1], [0, 2], [0, 1, 3], [0, 1, 2, 3, 4], [0, 1, 2, 3]]` | the ordinary case |
| `n = 5, edges = [[0, 1], [0, 2], [0, 3], [0, 4], [1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]` | `[[], [0], [0, 1], [0, 1, 2], [0, 1, 2, 3]]` | many paths |
| `n = 1, edges = []` | `[[]]` | one node |
| `n = 4, edges = [[0, 1], [1, 3], [0, 2], [2, 3]]` | `[[], [0], [0], [0, 1, 2]]` | a diamond, no duplicates |
| `n = 3, edges = [[2, 1], [1, 0]]` | `[[1, 2], [2], []]` | sources larger than targets |

**Common wrong turn here:** no test with an edge from a larger node to a smaller one.

## If you got stuck
- **At step 3:** a comprehension gap. In the first test, follow every path into node 6.
- **At step 5:** the real algorithmic difficulty. Ask "which nodes does s reach?" instead of "who reaches v?".
- **At step 7:** an implementation problem. Fresh visited set per source; process sources in increasing order.
