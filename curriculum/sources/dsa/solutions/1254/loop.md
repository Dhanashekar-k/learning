# 1254. Number of Closed Islands: model 7-step loop

[LeetCode 1254](https://leetcode.com/problems/number-of-closed-islands/) · Day 22, core · Tools allowed: Days 1 to 22 (grid DFS, Day 22).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Grid up to 100 × 100; here **0 is land and 1 is water** [Likely].
- 10^4 cells: one or two O(m·n) passes [Certain].

**Common wrong turn here:** treating 1 as land, as in Number of Islands.

## 2. Contract
- **Input:** `grid` with 0 = land, 1 = water.
- **Output:** the number of islands (4-connected land groups) that touch no border cell [Certain].
- **Edge cases the output must handle:**
  - land only on the border (0 closed islands);
  - one cell;
  - an island that touches the border through a long arm.

**Common wrong turn here:** counting all islands and then subtracting a guess.

## 3. Brute force
Label propagation on land cells until stable; count the label classes that contain no border cell. Time O((m·n)^2) worst case, space O(m·n) [Certain].

**Common wrong turn here:** checking only the island's first cell for border contact.

## 4. Target complexity
O(m·n) [Certain].

**Common wrong turn here:** one search per land cell.

## 5. Redundancy
> Propagation rediscovers each island many times, though sinking every border-connected island first (one multi-source traversal) leaves exactly the closed islands, which a normal island count then finds.

**Common wrong turn here:** "sweeps repeat" without the sink-the-border-first step.

## 6. Tool and invariant
> First flood every land cell reachable from border land into water; after that, every remaining island is closed, so count them with one traversal each.

**Common wrong turn here:** counting during the border flood.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For each border cell with 0, flood its island to 1.
2. For each remaining 0: `count += 1`, flood its island.
3. Return `count`.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[1, 1, 1, 1, 1, 1, 1, 0], [1, 0, 0, 0, 0, 1, 1, 0], [1, 0, 1, 0, 1, 1, 1, 0], [1, 0, 0, 0, 0, 1, 0, 1], [1, 1, 1, 1, 1, 1, 1, 0]]` | `2` | the ordinary case |
| `grid = [[0, 0, 1, 0, 0], [0, 1, 0, 1, 0], [0, 1, 1, 1, 0]]` | `1` | one enclosed cell |
| `grid = [[1]]` | `0` | water only |
| `grid = [[0]]` | `0` | land on the border |
| `grid = [[1, 1, 1], [1, 0, 1], [1, 1, 1]]` | `1` | a single closed cell |

**Common wrong turn here:** no test where all land touches the border.

## If you got stuck
- **At step 3:** a comprehension gap. In the first test, mark which islands touch the border.
- **At step 5:** the real algorithmic difficulty here is small: remove border islands first, then count.
- **At step 7:** an implementation problem. Remember 0 is land; flood both passes with an explicit stack.
