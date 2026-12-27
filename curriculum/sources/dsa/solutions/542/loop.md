# 542. 01 Matrix: model 7-step loop

[LeetCode 542](https://leetcode.com/problems/01-matrix/) · Day 23, core · Tools allowed: Days 1 to 23 (multi-source BFS, Day 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 10^4 cells in total; at least one 0 [Likely].
- A BFS from every 1 is O((m·n)^2) = 10^8: too slow in Python. One multi-source BFS is O(m·n) [Certain].

**Common wrong turn here:** a BFS from every 1 cell searching for the nearest 0.

## 2. Contract
- **Input:** `mat` of 0s and 1s.
- **Output:** a matrix where each cell holds the distance (up/down/left/right steps) to its nearest 0 [Certain].
- **Edge cases the output must handle:**
  - one cell (a 0);
  - a single 0 in a corner (distances grow across the grid);
  - all 0s.

**Common wrong turn here:** counting diagonal steps as 1.

## 3. Brute force
With no obstacles, the distance is the smallest Manhattan distance to any 0: for each cell, take the minimum over all zeros. Time O(m·n·z) for z zeros, space O(z) [Certain].

**Common wrong turn here:** a per-cell BFS that forgets a visited set.

## 4. Target complexity
O(m·n) [Certain].

**Common wrong turn here:** Dijkstra; all steps cost 1.

## 5. Redundancy
> The brute force compares every cell with every zero, though growing outward from all zeros at once reaches each cell first along its shortest route, so a single BFS settles every distance.

**Common wrong turn here:** "too many pairs" without reversing the search to start at the zeros.

## 6. Tool and invariant
> Multi-source BFS: all zeros enter the queue at distance 0 and 1-cells start unvisited; a cell's distance is fixed when it is first reached, as one more than the cell that reached it.

**Common wrong turn here:** updating a cell after it has been settled, which is never needed in BFS.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dist = 0` for zeros (queued), `−1` for ones.
2. Pop a cell; for each neighbour with `−1`, set `dist = dist[cell] + 1` and queue it.
3. Return `dist`.

| Input | Expected | What it catches |
|---|---|---|
| `mat = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]` | `[[0, 0, 0], [0, 1, 0], [0, 0, 0]]` | one 1 surrounded |
| `mat = [[0, 0, 0], [0, 1, 0], [1, 1, 1]]` | `[[0, 0, 0], [0, 1, 0], [1, 2, 1]]` | the ordinary case |
| `mat = [[0]]` | `[[0]]` | one cell |
| `mat = [[1, 0]]` | `[[1, 0]]` | one row |
| `mat = [[1, 1, 1], [1, 1, 1], [1, 1, 0]]` | `[[4, 3, 2], [3, 2, 1], [2, 1, 0]]` | a far corner |

**Common wrong turn here:** no test with a single distant zero.

## If you got stuck
- **At step 3:** a comprehension gap. Fill in the last test's distances by hand.
- **At step 5:** the real algorithmic difficulty. Start the BFS from all zeros together.
- **At step 7:** an implementation problem. Mark ones as unvisited (−1) and set distance on first reach.
