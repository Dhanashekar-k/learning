# 934. Shortest Bridge: model 7-step loop

[LeetCode 934](https://leetcode.com/problems/shortest-bridge/) · Day 47 (simulation) · Tools allowed: Days 1 to 47 (grid flood fill, Day 22; multi-source BFS, Day 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 2 ≤ n ≤ 100, n × n grid of 0/1 with exactly two islands (4-directional) [Likely].
- Pairwise distances between island cells are O(n^4) = 10^8; flood fill plus one BFS is O(n^2) [Certain].

**Common wrong turn here:** Manhattan distance between cells, which ignores nothing here but costs O(n^4).

## 2. Contract
- **Input:** `grid`.
- **Output:** the fewest 0s to flip so the two islands connect [Certain].
- **Edge cases the output must handle:**
  - islands diagonally adjacent (answer 1);
  - islands far apart;
  - one island wrapping around the other.

**Common wrong turn here:** counting the cells of the bridge including the endpoints.

## 3. Brute force
Label both islands; for every pair of cells (one from each), compute |dr| + |dc| − 1 and take the minimum. Time O(n^4), space O(n^2) [Certain].

**Common wrong turn here:** forgetting the −1 (the endpoints are land).

## 4. Target complexity
O(n^2) [Certain].

**Common wrong turn here:** Dijkstra; all steps cost 1.

## 5. Redundancy
> Comparing every pair of cells repeats distance work, though a BFS that starts from all cells of the first island at once reaches the second island at exactly the shortest distance.

**Common wrong turn here:** BFS from a single cell of the first island.

## 6. Tool and invariant
> Flood-fill the first island into the queue at distance 0; BFS layer d holds water cells exactly d steps from it; the first time a land cell of the other island is popped as a neighbour, the answer is the current layer.

**Common wrong turn here:** marking cells visited when popped instead of when pushed.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Find one land cell; flood fill its island, marking it and enqueueing all of its cells.
2. BFS outward by layers over 0s.
3. Return the layer when a 1 outside the first island is reached.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[0, 1], [1, 0]]` | `1` | diagonal islands |
| `grid = [[0, 1, 0], [0, 0, 0], [0, 0, 1]]` | `2` | the ordinary case |
| `grid = [[1, 1, 1, 1, 1], [1, 0, 0, 0, 1], [1, 0, 1, 0, 1], [1, 0, 0, 0, 1], [1, 1, 1, 1, 1]]` | `1` | island inside a ring |
| `grid = [[1, 0, 0, 0, 1]]` | `3` | a long straight gap |
| `grid = [[1, 0, 1], [1, 0, 1]]` | `1` | parallel islands |

**Common wrong turn here:** no island-in-a-ring test.

## If you got stuck
- **At step 3:** a comprehension gap. Count the flips in the second test.
- **At step 5:** the real algorithmic difficulty. Start the BFS from the whole first island.
- **At step 7:** an implementation problem. Enqueue the whole island at distance 0, then expand by layers.
