# 1129. Shortest Path with Alternating Colors: model 7-step loop

[LeetCode 1129](https://leetcode.com/problems/shortest-path-with-alternating-colors/) · Test 7, cold · Best tool: BFS over (node, colour of the last edge) states (Day 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 100; up to 400 red and 400 blue directed edges; self-loops and parallel edges allowed [Likely].
- BFS over 2n states is O(n + E) [Certain].

**Common wrong turn here:** a plain BFS over nodes, which forgets the colour of the edge used to arrive.

## 2. Contract
- **Input:** n, `redEdges`, `blueEdges` (directed).
- **Output:** `answer[x]` = length of the shortest path from 0 to x whose edge colours alternate, or −1 [Certain].
- **Edge cases the output must handle:**
  - node 0 (always 0);
  - nodes reachable only by a path that revisits a node in the other colour;
  - self-loops.

**Common wrong turn here:** marking a node visited once for both colours.

## 3. Brute force
DFS over all alternating walks of length ≤ 2n (longer walks repeat a state), recording the shortest arrival at each node. Time exponential, space O(n) [Certain].

**Common wrong turn here:** forbidding revisits of nodes, which can block the only alternating route.

## 4. Target complexity
O(n + E) [Certain].

**Common wrong turn here:** Dijkstra; all edges cost 1.

## 5. Redundancy
> Exploring every walk revisits the same situations, though what matters for the future is only the current node and the colour of the last edge, so BFS over those 2n states finds each shortest distance once.

**Common wrong turn here:** "walks repeat" without naming the state.

## 6. Tool and invariant
> BFS from (0, red) and (0, blue) at distance 0; from (u, c) follow edges of the other colour; the first time a state is reached is its shortest distance; answer[x] = min over the two colours.

**Common wrong turn here:** starting from only one colour at node 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Adjacency lists per colour.
2. BFS over (node, last colour) with visited per state.
3. Combine the two distances per node.

| Input | Expected | What it catches |
|---|---|---|
| `n = 3, redEdges = [[0, 1], [1, 2]], blueEdges = []` | `[0, 1, -1]` | colours must alternate |
| `n = 3, redEdges = [[0, 1]], blueEdges = [[2, 1]]` | `[0, 1, -1]` | edge direction |
| `n = 3, redEdges = [[0, 1]], blueEdges = [[1, 2]]` | `[0, 1, 2]` | the ordinary case |
| `n = 1, redEdges = [], blueEdges = []` | `[0]` | single node |
| `n = 3, redEdges = [[0, 1], [0, 2]], blueEdges = [[1, 0]]` | `[0, 1, 1]` | direct edge to node 2 |
| `n = 3, redEdges = [[1, 1], [0, 1]], blueEdges = [[1, 1], [1, 2]]` | `[0, 1, 2]` | self-loops |

**Common wrong turn here:** no test where a node must be reached through the other colour.

## If you got stuck
- **At step 3:** a comprehension gap. Why is node 2 unreachable in the first test?
- **At step 5:** the real algorithmic difficulty. What must a BFS state remember?
- **At step 7:** an implementation problem. Visited per (node, colour); start with both colours.
