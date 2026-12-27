# 2316. Count Unreachable Pairs of Nodes in an Undirected Graph: model 7-step loop

[LeetCode 2316](https://leetcode.com/problems/count-unreachable-pairs-of-nodes-in-an-undirected-graph/) · Day 26, mixed (unlabelled practice) · Best tool: component sizes by DFS (Day 24) or union-find (Day 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n up to 10^5; up to 2·10^5 edges [Likely].
- Checking all n(n − 1)/2 ≈ 5·10^9 pairs is impossible; the answer itself can reach about 5·10^9 (fine for Python, needs 64 bits elsewhere) [Certain].

**Common wrong turn here:** enumerating pairs instead of counting by component sizes.

## 2. Contract
- **Input:** n and `edges`.
- **Output:** the number of unordered pairs of nodes with no path between them [Certain].
- **Edge cases the output must handle:**
  - a connected graph (0);
  - no edges (n(n − 1)/2);
  - one node (0).

**Common wrong turn here:** counting ordered pairs (double the answer).

## 3. Brute force
Label each node's component with a traversal, then compare the labels of every pair. Time O(n^2 + E), space O(n + E) [Certain].

**Common wrong turn here:** running a fresh traversal for every pair.

## 4. Target complexity
O(n + E) [Certain].

**Common wrong turn here:** sorting components, which is not needed.

## 5. Redundancy
> Comparing every pair of labels is wasteful, though nodes in a component of size s are unreachable from exactly n − s nodes, so the answer is a sum over components.

**Common wrong turn here:** "pairs are many" without the size formula.

## 6. Tool and invariant
> Find component sizes; scanning components in any order with `seen` = nodes in earlier components, each component of size s adds `s · seen` unreachable pairs, so each unordered pair is counted once.

**Common wrong turn here:** summing `s · (n − s)` without halving.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build adjacency lists.
2. For each unvisited node, measure its component's size s by iterative DFS; `ans += s · seen`; `seen += s`.
3. Return `ans`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 3, edges = [[0, 1], [0, 2], [1, 2]]` | `0` | connected |
| `n = 7, edges = [[0, 2], [0, 5], [2, 4], [1, 6], [5, 4]]` | `14` | the ordinary case |
| `n = 1, edges = []` | `0` | one node |
| `n = 4, edges = []` | `6` | no edges |
| `n = 4, edges = [[0, 1], [2, 3]]` | `4` | two equal components |

**Common wrong turn here:** no edgeless test.

## If you got stuck
- **At step 3:** a comprehension gap. Find the components of the second test and their sizes.
- **At step 5:** the real algorithmic difficulty here is small: count pairs by sizes, not one by one.
- **At step 7:** an implementation problem. Accumulate with `seen` to avoid double counting.
