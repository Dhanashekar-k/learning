# 2045. Second Minimum Time to Reach Destination: model 7-step loop

[LeetCode 2045](https://leetcode.com/problems/second-minimum-time-to-reach-destination/) · Day 39 · Tools allowed: Days 1 to 39 (BFS keeping two distances per node, Day 39).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 10^4; up to 2·10^4 undirected edges; the graph is connected; 1 ≤ time, change ≤ 10^3 [Likely].
- Every edge takes the same time, and waiting at signals depends only on the arrival time, so total time grows strictly with the number of edges; a BFS over edge counts is O(n + E) [Certain].

**Common wrong turn here:** running Dijkstra on times with signal waits for every state, which is unnecessary because time is a monotone function of the edge count.

## 2. Contract
- **Input:** n, `edges` (1-indexed), `time`, `change`. Signals at every vertex start green, switch every `change` minutes; a journey may leave a vertex only while its signal is green; revisiting vertices and edges is allowed.
- **Output:** the second smallest strictly larger arrival time at vertex n starting from vertex 1 at time 0 [Certain].
- **Edge cases the output must handle:**
  - graphs where the second path is the shortest path plus a back-and-forth (2 extra edges);
  - an odd cycle giving a path with exactly 1 extra edge;
  - arriving during red and waiting.

**Common wrong turn here:** returning the same value twice when two different paths have equal length (the answer must be strictly larger).

## 3. Brute force
Compute the set of vertices reachable by walks of exactly L edges for L = 0, 1, 2, …; the two smallest L at which vertex n appears give the two smallest times, converted with the signal rule. Time O(L_max · E), space O(n) [Certain].

**Common wrong turn here:** enumerating simple paths only, which misses back-and-forth walks.

## 4. Target complexity
O(n + E) [Certain].

**Common wrong turn here:** a state space over (vertex, arrival time).

## 5. Redundancy
> Times depend only on how many edges were walked, so it suffices to know the two smallest distinct edge counts that reach vertex n, which a BFS that lets each vertex be reached at most twice (with different counts) finds.

**Common wrong turn here:** missing that only the edge count matters.

## 6. Tool and invariant
> BFS over (vertex, count) where each vertex keeps its first and second distinct arrival counts; a neighbour is pushed when its first count is unset or when this count is larger than its first and its second is unset; vertex n's second count gives the answer.

**Common wrong turn here:** letting a vertex record the same count twice as "second".

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `d1`, `d2` arrays of infinity; BFS queue starting at (1, 0).
2. For each popped (u, c), try every neighbour with c + 1 under the rule above.
3. Convert d2[n] edges to time: before each edge, if (t // change) is odd, wait to the next multiple of change; then add time.

| Input | Expected | What it catches |
|---|---|---|
| `n = 5, edges = [[1, 2], [1, 3], [1, 4], [3, 4], [4, 5]], time = 3, change = 5` | `13` | the ordinary case |
| `n = 2, edges = [[1, 2]], time = 3, change = 2` | `11` | back and forth with a red wait |
| `n = 3, edges = [[1, 2], [2, 3]], time = 1, change = 1` | `7` | waits at every step |
| `n = 3, edges = [[1, 2], [2, 3], [1, 3]], time = 2, change = 10` | `4` | an odd cycle gives one extra edge |
| `n = 4, edges = [[1, 2], [2, 3], [3, 4], [1, 4]], time = 1, change = 100` | `3` | a different route, no waits |

**Common wrong turn here:** no test where the second path is exactly one edge longer.

## If you got stuck
- **At step 3:** a comprehension gap. In the second test, why is the answer not 6?
- **At step 5:** the real algorithmic difficulty. Show that arrival time increases strictly with the number of edges.
- **At step 7:** an implementation problem. Distinct counts only; apply the red-light wait before each edge.
