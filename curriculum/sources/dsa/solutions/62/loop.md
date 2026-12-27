# 62. Unique Paths: model 7-step loop

[LeetCode 62](https://leetcode.com/problems/unique-paths/) · Day 31 · Tools allowed: Days 1 to 31 (grid DP, Day 31).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m, n ≤ 100; inputs are chosen so the answer is at most 2·10^9 [Likely].
- Enumerating paths is exponential; the grid DP is O(m·n) = 10^4 [Certain].

**Common wrong turn here:** assuming any (m, n) up to 100 × 100 is valid; the answer would have about 58 digits, which the answer bound rules out.

## 2. Contract
- **Input:** m rows and n columns; the robot starts top-left and moves only right or down.
- **Output:** the number of distinct paths to the bottom-right cell [Certain].
- **Edge cases the output must handle:**
  - a single row or column (one path);
  - a 1 × 1 grid (one path, the empty one);
  - large grids near the answer bound.

**Common wrong turn here:** returning 0 for 1 × 1.

## 3. Brute force
`paths(i, j) = paths(i − 1, j) + paths(i, j − 1)` with `paths = 1` on the first row and column, by plain recursion. Time O(C(m + n − 2, m − 1)), exponential, space O(m + n) [Certain].

**Common wrong turn here:** forgetting the boundary row and column base case.

## 4. Target complexity
O(m·n) time and O(n) space, or O(min(m, n)) with the binomial coefficient [Certain].

**Common wrong turn here:** computing factorials as floats, which loses precision.

## 5. Redundancy
> The recursion counts paths into the same cell over and over, though the number of paths into a cell depends only on its position, so one value per cell suffices.

**Common wrong turn here:** "too many paths" without naming the cell as the state.

## 6. Tool and invariant
> Keep one row: after processing row i, `row[j]` is the number of paths to (i, j); updating left to right, `row[j] += row[j − 1]` adds paths from the left to those already counted from above.

**Common wrong turn here:** updating right to left, which mixes values from two different rows.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `row = [1] · n`.
2. Repeat m − 1 times: for j = 1..n − 1, `row[j] += row[j − 1]`.
3. Return `row[−1]`.

| Input | Expected | What it catches |
|---|---|---|
| `m = 3, n = 7` | `28` | the ordinary case |
| `m = 3, n = 2` | `3` | small grid |
| `m = 1, n = 1` | `1` | single cell |
| `m = 1, n = 5` | `1` | single row |
| `m = 10, n = 10` | `48620` | larger grid |

**Common wrong turn here:** no single-row test.

## If you got stuck
- **At step 3:** a comprehension gap. Count the paths in a 2 × 3 grid by hand.
- **At step 5:** the real algorithmic difficulty here is small: a cell is entered from above or from the left.
- **At step 7:** an implementation problem. Update left to right.
