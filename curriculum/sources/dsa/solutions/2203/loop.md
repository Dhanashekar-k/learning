# 2203. Minimum Weighted Subgraph With the Required Paths: model 7-step loop

[LeetCode 2203](https://leetcode.com/problems/minimum-weighted-subgraph-with-the-required-paths/) · Day 39, optional · Tools allowed: Days 1 to 39 (shortest paths beyond Dijkstra, Day 39)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 3 ≤ n ≤ 10^5, edges ≤ 10^5, directed, weights ≥ 1 [Likely].
- Three Dijkstra runs: O(E log V) [Certain].

**Common wrong turn here:** adding the two shortest paths to dest (shared edges are counted twice).

## 2. Contract
- **Input:** n, `edges` [from, to, w], src1, src2, dest.
- **Output:** the minimum total weight of a subgraph where both sources reach dest, or −1 [Certain].
- **Edge cases the output must handle:**
  - paths that meet before dest;
  - dest unreachable (−1);
  - parallel edges.

**Common wrong turn here:** treating edges as undirected.

## 3. Brute force
All-pairs distances (Floyd-Warshall), then the minimum over meeting vertex v of d(src1, v) + d(src2, v) + d(v, dest). Time O(n³), space O(n²) [Certain].

**Common wrong turn here:** restricting the meeting vertex to dest.

## 4. Target complexity
O(E log V) [Certain].

**Common wrong turn here:** nothing much faster.

## 5. Redundancy
> All-pairs distances compute n² values though only three rows are needed: from src1, from src2, and to dest (from dest on the reversed graph).

**Common wrong turn here:** not naming the reversed graph.

## 6. Tool and invariant
> An optimal subgraph contains a vertex v where the two paths merge, after which they share one path to dest; its cost is d1[v] + d2[v] + d3[v], and every v gives a valid subgraph of at most that cost.

**Common wrong turn here:** running the third Dijkstra on the forward graph.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Dijkstra from src1 and src2 on the graph, from dest on the reversed graph.
2. Answer = min over v of the three sums.
3. −1 if infinite.

| Input | Expected | What it catches |
|---|---|---|
| `n = 6, edges = [[0, 2, 2], [0, 5, 6], [1, 0, 3], [1, 4, 5], [2, 1, 1], [2, 3, 3], [2, 3, 4], [3, 4, 2], [4, 5, 1]], src1 = 0, src2 = 1, dest = 5` | `9` | the ordinary case |
| `n = 3, edges = [[0, 1, 1], [2, 1, 1]], src1 = 0, src2 = 1, dest = 2` | `-1` | unreachable |
| `n = 3, edges = [[0, 2, 5], [1, 2, 7]], src1 = 0, src2 = 1, dest = 2` | `12` | meet at dest |
| `n = 4, edges = [[0, 3, 1], [1, 3, 1], [3, 2, 1]], src1 = 0, src2 = 1, dest = 2` | `3` | meet before dest |

**Common wrong turn here:** no meet-before-dest test.

## If you got stuck
- **At step 3:** a comprehension gap. Where do the two paths merge in the first test?
- **At step 5:** the real algorithmic difficulty. After merging, what do the paths share?
- **At step 7:** an implementation problem. Reverse the graph for the dest distances.
