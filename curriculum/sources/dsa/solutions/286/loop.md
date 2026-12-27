# 286. Walls and Gates: model 7-step loop

[LeetCode 286](https://leetcode.com/problems/walls-and-gates/) (Premium) · Day 28, coverage set · Tools allowed: Days 1 to 28 (multi-source BFS, Day 23).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Grid up to 250 × 250 with −1 (wall), 0 (gate) and 2147483647 (empty room) [Likely].
- A BFS from every room is O((m·n)^2) ≈ 4·10^9: too slow. One multi-source BFS from all gates is O(m·n) [Certain].

**Common wrong turn here:** a BFS from each gate overwriting distances, which repeats work and can be quadratic.

## 2. Contract
- **Input:** `rooms`, modified in place (nothing returned).
- **Output:** every empty room holds its distance (4 directions) to the nearest gate; rooms that cannot reach a gate keep 2147483647 [Certain].
- **Edge cases the output must handle:**
  - no gates (nothing changes);
  - unreachable rooms;
  - a grid of only walls.

**Common wrong turn here:** writing 0 or −1 into unreachable rooms.

## 3. Brute force
From every empty room, BFS until the first gate is found and store that distance. Time O((m·n)^2), space O(m·n) [Certain].

**Common wrong turn here:** updating the grid during the per-room searches, which mixes distances into later searches.

## 4. Target complexity
O(m·n) [Certain].

**Common wrong turn here:** DFS from gates, which can revisit cells many times.

## 5. Redundancy
> The brute force searches outward from every room separately, though searching outward from all gates at once reaches each room first along its shortest route.

**Common wrong turn here:** "searches repeat" without reversing to start from the gates.

## 6. Tool and invariant
> Multi-source BFS seeded with every gate; a room is written when first reached (it still holds 2147483647), with the distance of the cell that reached it plus one, and that value is final.

**Common wrong turn here:** testing for "empty" with `> 0` but forgetting walls are −1, or using a separate visited set when the INF value already serves.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Queue every gate.
2. Pop a cell; for each neighbour still equal to 2147483647, set it to the cell's value plus one and queue it.
3. Return nothing (in place).

| Input | Expected | What it catches |
|---|---|---|
| `rooms = [[2147483647, -1, 0, 2147483647], [2147483647, 2147483647, 2147483647, -1], [2147483647, -1, 2147483647, -1], [0, -1, 2147483647, 2147483647]]` | `[[3, -1, 0, 1], [2, 2, 1, -1], [1, -1, 2, -1], [0, -1, 3, 4]]` | the ordinary case |
| `rooms = [[-1]]` | `[[-1]]` | a wall only |
| `rooms = [[2147483647]]` | `[[2147483647]]` | no gate |
| `rooms = [[0, 2147483647]]` | `[[0, 1]]` | one step |
| `rooms = [[0, -1, 2147483647]]` | `[[0, -1, 2147483647]]` | unreachable room |

**Common wrong turn here:** no unreachable-room test.

## If you got stuck
- **At step 3:** a comprehension gap. Fill the first test's distances by hand.
- **At step 5:** the real algorithmic difficulty. Same as 01 Matrix: start BFS from all gates at once.
- **At step 7:** an implementation problem. Use the INF value as "unvisited"; write distances when queueing.
