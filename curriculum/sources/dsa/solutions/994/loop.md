# 994. Rotting Oranges: model 7-step loop

[LeetCode 994](https://leetcode.com/problems/rotting-oranges/) · Day 23, core · Tools allowed: Days 1 to 23 (multi-source BFS, Day 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Grid up to 10 × 10 with 0 (empty), 1 (fresh), 2 (rotten) [Likely].
- Tiny: even minute-by-minute full-grid simulation passes; BFS is the clean O(m·n) form [Certain].

**Common wrong turn here:** one BFS per rotten orange, taking the minimum per cell afterwards.

## 2. Contract
- **Input:** `grid`.
- **Output:** the minutes until no fresh orange remains (each minute, fresh oranges next to rotten ones rot), or −1 if some fresh orange never rots [Certain].
- **Edge cases the output must handle:**
  - no fresh oranges at the start (0);
  - a fresh orange with no rotten neighbour path (−1);
  - several rotten sources spreading together.

**Common wrong turn here:** returning the number of BFS levels including the final empty one (off by one).

## 3. Brute force
Simulate minute by minute: scan the grid, collect fresh oranges next to rotten ones, rot them, count the minute; stop when nothing changes. Time O((m·n)^2), space O(m·n) [Certain].

**Common wrong turn here:** rotting oranges during the scan, which lets rot spread several cells in one minute.

## 4. Target complexity
O(m·n) [Certain].

**Common wrong turn here:** starting separate searches from each source.

## 5. Redundancy
> The simulation rescans the whole grid every minute, though only the oranges that rotted in the last minute can rot new ones, which a queue processed level by level holds.

**Common wrong turn here:** "scans repeat" without the frontier.

## 6. Tool and invariant
> Multi-source BFS with all initially rotten oranges at distance 0; each level of the queue is the set of oranges that rot at that minute, so the number of levels that rot something is the answer if no fresh orange is left.

**Common wrong turn here:** forgetting to count fresh oranges first, so the −1 case cannot be detected.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Queue all 2s; count the 1s.
2. While the queue is non-empty and fresh remain: process one level, rotting neighbours (decrementing fresh), then `minutes += 1`.
3. Return `minutes` if `fresh == 0`, else −1.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[2, 1, 1], [1, 1, 0], [0, 1, 1]]` | `4` | the ordinary case |
| `grid = [[2, 1, 1], [0, 1, 1], [1, 0, 1]]` | `-1` | an unreachable orange |
| `grid = [[0, 2]]` | `0` | nothing fresh |
| `grid = [[0]]` | `0` | empty grid cell only |
| `grid = [[1]]` | `-1` | fresh with no source |
| `grid = [[2, 2], [1, 1]]` | `1` | two sources |

**Common wrong turn here:** no test with zero fresh oranges.

## If you got stuck
- **At step 3:** a comprehension gap. Simulate the first test minute by minute.
- **At step 5:** the real algorithmic difficulty here is small: BFS levels are minutes.
- **At step 7:** an implementation problem. Count only levels that rot something; check fresh at the end.
