# 1514. Path with Maximum Probability: model 7-step loop

[LeetCode 1514](https://leetcode.com/problems/path-with-maximum-probability/) · Test 4, cold · Best tool: Dijkstra with a max-heap (Day 25).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size. LeetCode's Python signature names the endpoints `start_node` and `end_node` [Likely]; older versions used `start` and `end`.

## 1. Constraints
- n up to 10^4 nodes; up to 2·10^4 undirected edges, each with a success probability in [0, 1]; at most one edge per pair [Likely].
- Answers within about 10^−5 are accepted [Likely].
- Bellman-Ford is O(n·E) = 2·10^8: too slow in Python. Dijkstra is O(E log n) [Certain].

**Common wrong turn here:** BFS by number of edges, which ignores the probabilities.

## 2. Contract
- **Input:** n, `edges`, `succProb`, `start_node`, `end_node`.
- **Output:** the largest product of edge probabilities over paths from start to end, or 0 if there is no path [Certain].
- **Edge cases the output must handle:**
  - end unreachable (0);
  - edges with probability 0;
  - a path with more edges beating a shorter one.

**Common wrong turn here:** adding probabilities instead of multiplying.

## 3. Brute force
Bellman-Ford style: set `best[start] = 1`, then n − 1 times relax every edge in both directions with `best[u] · p`. Time O(n·E), space O(n) [Certain].

**Common wrong turn here:** enumerating all simple paths (exponential).

## 4. Target complexity
O((n + E) log n) [Certain].

**Common wrong turn here:** Floyd-Warshall, O(n^3).

## 5. Redundancy
> Bellman-Ford relaxes every edge n − 1 times, though multiplying by probabilities at most 1 never increases a path's value, so the node with the highest tentative value is already final, exactly as in Dijkstra.

**Common wrong turn here:** "relaxations repeat" without the monotonicity that makes greedy correct.

## 6. Tool and invariant
> Dijkstra with a max-heap of probabilities: the popped node with the largest tentative probability is final because every other route to it passes through a node with no larger value and only multiplies by numbers at most 1.

**Common wrong turn here:** using a min-heap on probabilities, which pops the worst path first.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build adjacency lists with probabilities; `best = [0] · n`, `best[start] = 1`.
2. Max-heap (negate values): pop; skip stale entries; stop at `end_node`; relax neighbours with `best[u] · p`.
3. Return `best[end_node]`.

| Input | Expected | What it catches |
|---|---|---|
| `n = 3, edges = [[0, 1], [1, 2], [0, 2]], succProb = [0.5, 0.5, 0.2], start_node = 0, end_node = 2` | `0.25` | two edges beat one |
| `n = 3, edges = [[0, 1], [1, 2], [0, 2]], succProb = [0.5, 0.5, 0.3], start_node = 0, end_node = 2` | `0.3` | the direct edge wins |
| `n = 3, edges = [[0, 1]], succProb = [0.5], start_node = 0, end_node = 2` | `0.0` | unreachable |
| `n = 2, edges = [[0, 1]], succProb = [0.0], start_node = 0, end_node = 1` | `0.0` | zero-probability edge |
| `n = 4, edges = [[0, 3], [0, 1], [1, 2], [2, 3]], succProb = [0.5, 0.9, 0.9, 0.9], start_node = 0, end_node = 3` | `0.729` | three edges beat one |

**Common wrong turn here:** comparing floats exactly; the checker allows 10^−9.

## If you got stuck
- **At step 3:** a comprehension gap. Compute both paths' products in the first test.
- **At step 5:** the real algorithmic difficulty. Why does Dijkstra still work when we maximise a product of numbers at most 1?
- **At step 7:** an implementation problem. Negate for the max-heap; skip stale entries.
