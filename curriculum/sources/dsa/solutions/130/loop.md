# 130. Surrounded Regions: model 7-step loop

[LeetCode 130](https://leetcode.com/problems/surrounded-regions/) · Day 22, core · Tools allowed: Days 1 to 22 (grid DFS from the border, Day 22).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Board up to 200 × 200 of `"X"` and `"O"`; modify it in place [Likely].
- 4·10^4 cells: O(m·n) needed; a border-connected region can hold almost every cell [Certain].

**Common wrong turn here:** checking each `O` region for border contact by searching from inside it, then forgetting to share the result across the region.

## 2. Contract
- **Input:** `board`, changed in place (nothing returned).
- **Output:** every `O` region that does not touch the border becomes `X`; border-connected `O` regions stay [Certain].
- **Edge cases the output must handle:**
  - a one-cell board;
  - all `O`s (all touch the border);
  - an `O` connected to the border only through a winding path.

**Common wrong turn here:** treating diagonal contact as connection.

## 3. Brute force
Repeatedly sweep the board marking any `O` on the border or next to a marked `O`, until a sweep marks nothing; flip every unmarked `O`. Time O((m·n)^2) worst case, space O(m·n) [Certain].

**Common wrong turn here:** flipping during the sweep, which corrupts later checks.

## 4. Target complexity
O(m·n) [Certain].

**Common wrong turn here:** one search per inner `O` cell (O((m·n)^2)).

## 5. Redundancy
> The sweeps rediscover border connections many times, though every `O` that survives is reachable from some border `O`, so one traversal starting from all border `O`s marks every survivor at once.

**Common wrong turn here:** "searches repeat" without reversing the question (start from the border).

## 6. Tool and invariant
> Multi-source DFS from all border `O`s marks every border-connected `O` as safe (temporarily `#`); afterwards every remaining `O` is surrounded and becomes `X`, and every `#` goes back to `O`.

**Common wrong turn here:** forgetting to restore the temporary marks.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Push every border `O`, marking it `#`; DFS marking `O` neighbours `#`.
2. Sweep: `O → X`, `# → O`.
3. Return nothing (in place).

| Input | Expected | What it catches |
|---|---|---|
| `board = [["X", "X", "X", "X"], ["X", "O", "O", "X"], ["X", "X", "O", "X"], ["X", "O", "X", "X"]]` | `[["X", "X", "X", "X"], ["X", "X", "X", "X"], ["X", "X", "X", "X"], ["X", "O", "X", "X"]]` | the ordinary case |
| `board = [["X"]]` | `[["X"]]` | one cell |
| `board = [["O"]]` | `[["O"]]` | a border `O` |
| `board = [["O", "O"], ["O", "O"]]` | `[["O", "O"], ["O", "O"]]` | everything on the border |
| `board = [["X", "X", "X"], ["X", "O", "X"], ["X", "X", "X"]]` | `[["X", "X", "X"], ["X", "X", "X"], ["X", "X", "X"]]` | a single surrounded cell |

**Common wrong turn here:** no test with a winding escape path (the checker's random boards include them).

## If you got stuck
- **At step 3:** a comprehension gap. In the first test, explain why the bottom `O` survives.
- **At step 5:** the real algorithmic difficulty. Ask which cells survive, and search from them.
- **At step 7:** an implementation problem. Mark safe cells with a third symbol, then do one final sweep.
