# 882. Reachable Nodes In Subdivided Graph: model 7-step loop

[LeetCode 882](https://leetcode.com/problems/reachable-nodes-in-subdivided-graph/) · Day 39, optional · Tools allowed: Days 1 to 39 (shortest paths beyond Dijkstra, Day 39)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- n ≤ 3000, edges ≤ 10^4, cnt ≤ 10^4, maxMoves ≤ 10^9 [Likely].
- Building the subdivided graph could need 10^8 nodes; Dijkstra on the original graph is O(E log V) [Certain].

**Common wrong turn here:** materialising every new node.

## 2. Contract
- **Input:** `edges` [u, v, cnt], maxMoves, n.
- **Output:** the number of nodes (original and new) within maxMoves moves of node 0 [Certain].
- **Edge cases the output must handle:**
  - cnt = 0 edges;
  - both ends reach into the same edge (cap at cnt);
  - isolated node 0.

**Common wrong turn here:** counting new nodes on an edge twice when both sides reach them.

## 3. Brute force
Build the subdivided graph and BFS from 0 up to maxMoves. Time O(V + Σ cnt), space the same [Certain].

**Common wrong turn here:** stopping BFS one level early.

## 4. Target complexity
O(E log V) [Certain].

**Common wrong turn here:** nothing much faster.

## 5. Redundancy
> The BFS walks every new node, though new nodes on an edge are reachable from its two ends in contiguous stretches, so only the original nodes' distances are needed (edge weight cnt + 1).

**Common wrong turn here:** not naming the per-edge stretch.

## 6. Tool and invariant
> With d = Dijkstra distances using weight cnt + 1, an edge contributes min(cnt, max(0, M − d[u]) + max(0, M − d[v])) new nodes.

**Common wrong turn here:** using weight cnt instead of cnt + 1.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Dijkstra from 0 with weights cnt + 1.
2. Count original nodes with d ≤ M.
3. Add each edge's capped stretch.

| Input | Expected | What it catches |
|---|---|---|
| `edges = [[0, 1, 10], [0, 2, 1], [1, 2, 2]], maxMoves = 6, n = 3` | `13` | the ordinary case |
| `edges = [[0, 1, 4], [1, 2, 6], [0, 2, 8], [1, 3, 1]], maxMoves = 10, n = 4` | `23` | larger |
| `edges = [[1, 2, 4], [1, 4, 5], [1, 3, 1], [2, 3, 4], [3, 4, 5]], maxMoves = 17, n = 5` | `1` | node 0 isolated |
| `edges = [], maxMoves = 0, n = 1` | `1` | single node |

**Common wrong turn here:** no isolated-start test.

## If you got stuck
- **At step 3:** a comprehension gap. Count the reachable new nodes on edge (0, 1) in the first test.
- **At step 5:** the real algorithmic difficulty. Which original distances matter?
- **At step 7:** an implementation problem. Cap each edge at cnt.
