# 1557. Minimum Number of Vertices to Reach All Nodes: model 7-step loop

[LeetCode 1557](https://leetcode.com/problems/minimum-number-of-vertices-to-reach-all-nodes/) · Day 34 (mixed set) · Tools allowed: Days 1 to 34 (in-degrees, Day 24).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 10^5; 1 to 10^5 directed edges; the graph is acyclic and the answer is unique [Likely].
- O(n + E) [Certain].

**Common wrong turn here:** running a search from every node to see what it reaches.

## 2. Contract
- **Input:** n and `edges` of a DAG.
- **Output:** the smallest set of nodes from which every node is reachable, in any order [Certain].
- **Edge cases the output must handle:**
  - isolated nodes (they must be in the set);
  - several sources pointing to one node;
  - a single chain.

**Common wrong turn here:** forgetting isolated nodes, which appear in no edge.

## 3. Brute force
Try subsets in increasing size and return the first from which a search reaches every node. Time O(2^n · (n + E)), space O(n) [Certain].

**Common wrong turn here:** greedily picking the node that reaches the most others, which can pick a non-source.

## 4. Target complexity
O(n + E) [Certain].

**Common wrong turn here:** a topological sort, which is more than needed.

## 5. Redundancy
> Searching subsets ignores that a node with an incoming edge is reachable from its parent's source anyway, while a node with no incoming edge can only be reached from itself, so the answer is exactly the nodes with in-degree 0.

**Common wrong turn here:** "subsets are many" without the in-degree argument.

## 6. Tool and invariant
> Mark every edge target; the unmarked nodes (in-degree 0) are necessary, and in a DAG walking backwards from any node always ends at one of them, so they suffice.

**Common wrong turn here:** claiming sufficiency without using acyclicity.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `has_in = [False] · n`; mark each edge's target.
2. Collect the unmarked nodes.
3. Return them.

| Input | Expected | What it catches |
|---|---|---|
| `n = 6, edges = [[0, 1], [0, 2], [2, 5], [3, 4], [4, 2]]` | `[0, 3]` | the ordinary case |
| `n = 5, edges = [[0, 1], [2, 1], [3, 1], [1, 4], [2, 4]]` | `[0, 2, 3]` | several sources |
| `n = 2, edges = [[0, 1]]` | `[0]` | one edge |
| `n = 3, edges = [[0, 1]]` | `[0, 2]` | an isolated node |
| `n = 4, edges = [[1, 0], [2, 0], [3, 0]]` | `[1, 2, 3]` | all point to one node |

**Common wrong turn here:** comparing order; the checker sorts.

## If you got stuck
- **At step 3:** a comprehension gap. In the first test, which nodes can nobody reach?
- **At step 5:** the real algorithmic difficulty here is small: necessary means no incoming edge, and that is also enough in a DAG.
- **At step 7:** an implementation problem. Include isolated nodes.
