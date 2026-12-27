# 1926. Nearest Exit from Entrance in Maze: model 7-step loop

[LeetCode 1926](https://leetcode.com/problems/nearest-exit-from-entrance-in-maze/) · Day 23, core · Tools allowed: Days 1 to 23 (BFS on grids, Day 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Maze up to 100 × 100 of `"."` (open) and `"+"` (wall); the entrance is an open cell [Likely].
- One BFS over 10^4 cells [Certain].

**Common wrong turn here:** counting the entrance itself as an exit when it lies on the border.

## 2. Contract
- **Input:** `maze` and `entrance = [r, c]`.
- **Output:** the fewest steps (up/down/left/right) from the entrance to any open border cell other than the entrance, or −1 [Certain].
- **Edge cases the output must handle:**
  - the entrance on the border (it does not count);
  - no reachable exit;
  - a one-cell maze.

**Common wrong turn here:** returning 0 when the entrance is on the border.

## 3. Brute force
Bellman-Ford style: distance 0 at the entrance, then sweep the maze relaxing open cells from their neighbours until stable; take the minimum over open border cells other than the entrance. Time O((m·n)^2), space O(m·n) [Certain].

**Common wrong turn here:** relaxing walls.

## 4. Target complexity
O(m·n) [Certain].

**Common wrong turn here:** a BFS from every border cell.

## 5. Redundancy
> The sweeps settle far more than needed, though BFS from the entrance reaches cells in order of distance, so the first border cell dequeued (other than the entrance) is the nearest exit.

**Common wrong turn here:** "sweeps repeat" without stopping at the first exit.

## 6. Tool and invariant
> BFS from the entrance, marking cells when queued; when a cell other than the entrance on the border is dequeued (or discovered), its distance is the minimum over all exits.

**Common wrong turn here:** checking for exits only after the whole BFS, which works but does extra work.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Mark the entrance as a wall (visited); queue it with distance 0.
2. For each neighbour that is open: if it is on the border, return `d + 1`; else mark and queue it.
3. Return −1.

| Input | Expected | What it catches |
|---|---|---|
| `maze = [["+", "+", ".", "+"], [".", ".", ".", "+"], ["+", "+", "+", "."]], entrance = [1, 2]` | `1` | the ordinary case |
| `maze = [["+", "+", "+"], [".", ".", "."], ["+", "+", "+"]], entrance = [1, 0]` | `2` | the entrance on the border |
| `maze = [[".", "+"]], entrance = [0, 0]` | `-1` | no other exit |
| `maze = [["."]], entrance = [0, 0]` | `-1` | one cell |
| `maze = [[".", "."]], entrance = [0, 0]` | `1` | a neighbour exit |

**Common wrong turn here:** no test with the entrance on the border.

## If you got stuck
- **At step 3:** a comprehension gap. Mark every exit in the second test and count steps.
- **At step 5:** the real algorithmic difficulty here is small: BFS, stop at the first exit.
- **At step 7:** an implementation problem. Exclude the entrance by marking it before the search.
