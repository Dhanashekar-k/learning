# Maximum Rectangles: model 7-step loop

[Maximal Rectangle (LeetCode 85, Striver A2Z item)](https://leetcode.com/problems/maximal-rectangle/) · Day 9, optional · Tools allowed: Days 1 to 9 (monotonic stack and deque, Day 9); it reuses Largest Rectangle in Histogram (LeetCode 84, Day 14)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ rows, cols ≤ 200; cells '0' or '1' [Likely].
- All rectangles are O(R^2 C^2); histograms per row with a stack are O(R · C) [Certain].

**Common wrong turn here:** looking only for squares.

## 2. Contract
- **Input:** `matrix` of '0'/'1' characters.
- **Output:** the area of the largest all-'1' rectangle [Certain].
- **Edge cases the output must handle:**
  - all zeros (0);
  - a single row;
  - the best rectangle spanning several rows.

**Common wrong turn here:** treating the cells as integers.

## 3. Brute force
For every top-left cell, extend down row by row while tracking the narrowest run of 1s to the right. Time O(R^2 · C), space O(C) [Certain].

**Common wrong turn here:** checking every rectangle cell by cell (O(R^3 C^3)).

## 4. Target complexity
O(R · C) [Certain].

**Common wrong turn here:** DP for squares, which solves a different problem.

## 5. Redundancy
> Rectangles ending on the same row share their column heights, so treating each row as a histogram of consecutive 1s above it turns the problem into R runs of Largest Rectangle in Histogram, each O(C) with a monotonic stack.

**Common wrong turn here:** not naming the histogram reduction.

## 6. Tool and invariant
> heights[c] = number of consecutive '1's ending at the current row in column c; the best rectangle whose bottom edge lies on this row is the largest rectangle in that histogram.

**Common wrong turn here:** not resetting heights[c] to 0 on a '0'.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. heights = [0] · C.
2. For each row: update heights; run the histogram stack.
3. Return the best area.

| Input | Expected | What it catches |
|---|---|---|
| `matrix = [["1","0","1","0","0"],["1","0","1","1","1"],["1","1","1","1","1"],["1","0","0","1","0"]]` | `6` | the ordinary case |
| `matrix = [["0"]]` | `0` | zero |
| `matrix = [["1"]]` | `1` | one cell |
| `matrix = [["1","1"],["1","1"]]` | `4` | full matrix |
| `matrix = [["0","1"],["1","0"]]` | `1` | diagonal |

**Common wrong turn here:** no all-zero test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the histogram for row 3 of the first test.
- **At step 5:** the real algorithmic difficulty. How does each row become a histogram?
- **At step 7:** an implementation problem. Reset heights on zeros.
