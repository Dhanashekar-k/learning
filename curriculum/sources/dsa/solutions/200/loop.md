# 200. Number of Islands: model 7-step loop

[LeetCode 200](https://leetcode.com/problems/number-of-islands/) · Day 22, core · Tools allowed: Days 1 to 22 (grid DFS, Day 22).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Grid up to 300 × 300 of `"1"` (land) and `"0"` (water) [Likely].
- 9·10^4 cells: one O(m·n) pass is needed. A single island can hold all 9·10^4 cells, so recursive DFS would overflow Python's stack [Certain].

**Common wrong turn here:** recursive DFS without thinking about depth.

## 2. Contract
- **Input:** `grid` of strings `"1"`/`"0"`.
- **Output:** the number of islands: maximal groups of land cells connected up, down, left or right [Certain].
- **Edge cases the output must handle:**
  - no land;
  - one cell;
  - diagonal-only contact (separate islands);
  - one island covering everything.

**Common wrong turn here:** comparing with the integer 1 instead of the string `"1"`.

## 3. Brute force
Give every land cell its own label; repeatedly sweep the grid letting each land cell take the smallest label among itself and its land neighbours, until nothing changes; count distinct labels. Time O((m·n)^2) worst case, space O(m·n) [Certain].

**Common wrong turn here:** counting land cells instead of components.

## 4. Target complexity
O(m·n) [Certain].

**Common wrong turn here:** starting a fresh search from every land cell without marking visited ones (O((m·n)^2)).

## 5. Redundancy
> The label sweeps revisit settled cells over and over, though one traversal from an unvisited land cell marks its entire island at once, so each cell is handled a constant number of times.

**Common wrong turn here:** "sweeps repeat" without "one traversal per island".

## 6. Tool and invariant
> Scan cells in order; each unvisited land cell starts a new island, and an iterative DFS sinks (marks) every land cell connected to it, so later scans never count that island again.

**Common wrong turn here:** marking cells when popped instead of when pushed, which pushes cells repeatedly.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `count = 0`; for each cell that is `"1"`: `count += 1`, set it to `"0"`, push it.
2. Pop cells; push each `"1"` neighbour after setting it to `"0"`.
3. Return `count`.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [["1", "1", "0"], ["1", "1", "0"], ["0", "0", "1"]]` | `2` | the ordinary case |
| `grid = [["0"]]` | `0` | no land |
| `grid = [["1"]]` | `1` | one cell |
| `grid = [["1", "0", "1"], ["0", "1", "0"], ["1", "0", "1"]]` | `5` | diagonal contact only |
| `grid = [["1", "1", "1"], ["0", "1", "0"], ["1", "1", "1"]]` | `1` | a winding island |

**Common wrong turn here:** no diagonal test.

## If you got stuck
- **At step 3:** a comprehension gap. Circle the islands in the fourth test.
- **At step 5:** the real algorithmic difficulty here is small: one traversal per island, marking as you go.
- **At step 7:** an implementation problem. Use an explicit stack; mark on push.
