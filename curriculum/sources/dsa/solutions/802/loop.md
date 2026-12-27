# 802. Find Eventual Safe States: model 7-step loop

[LeetCode 802](https://leetcode.com/problems/find-eventual-safe-states/) · Day 24, optional · Tools allowed: Days 1 to 24 (adjacency lists, cycle detection and topological order, Day 24)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^4, edges up to 4 · 10^4; self-loops possible [Likely].
- O(n + m) is the target [Certain].

**Common wrong turn here:** recursive DFS without a raised limit (paths can be 10^4 long).

## 2. Contract
- **Input:** `graph` as adjacency lists.
- **Output:** the sorted list of nodes from which every path ends at a terminal node [Certain].
- **Edge cases the output must handle:**
  - self-loop (unsafe);
  - no edges at all (all safe);
  - a node that only leads into a cycle.

**Common wrong turn here:** calling a node safe because one of its paths ends.

## 3. Brute force
Compute each node's reachable set, mark nodes that reach themselves as on a cycle, and call a node safe when neither it nor anything it reaches is on a cycle. Time O(n · (n + m)), space O(n²) [Certain].

**Common wrong turn here:** forgetting nodes that reach a cycle without being on it.

## 4. Target complexity
O(n + m) [Certain].

**Common wrong turn here:** O(n · (n + m)) per-node searches.

## 5. Redundancy
> Per-node searches redo the same exploration from every start, though safety propagates backward from terminal nodes: a node is safe exactly when all its successors are safe.

**Common wrong turn here:** not naming the backward propagation.

## 6. Tool and invariant
> In the reversed graph, a node enters the queue when its remaining out-degree reaches 0, which happens exactly when all its successors have been proven safe.

**Common wrong turn here:** using in-degree of the original graph instead of out-degree.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Reverse the edges; out[u] = len(graph[u]).
2. Queue nodes with out 0; pop v, decrement out of each predecessor, enqueue at 0.
3. Return the safe nodes in order.

| Input | Expected | What it catches |
|---|---|---|
| `graph = [[1, 2], [2, 3], [5], [0], [5], [], []]` | `[2, 4, 5, 6]` | the ordinary case |
| `graph = [[1, 2, 3, 4], [1, 2], [3, 4], [0, 4], []]` | `[4]` | self-loop and cycle |
| `graph = [[]]` | `[0]` | terminal only |
| `graph = [[0]]` | `[]` | self-loop |

**Common wrong turn here:** no self-loop test.

## If you got stuck
- **At step 3:** a comprehension gap. Which nodes are terminal in the first test?
- **At step 5:** the real algorithmic difficulty. When is a node safe in terms of its successors?
- **At step 7:** an implementation problem. Propagate backward from terminals.
