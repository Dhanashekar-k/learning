# 2013. Detect Squares: model 7-step loop

[LeetCode 2013](https://leetcode.com/problems/detect-squares/) · Day 28, coverage set · Tools allowed: Days 1 to 28 (hash counting, Day 3; design practice, Day 26).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Coordinates from 0 to 1000; up to 3000 calls in total; duplicate points are allowed and count separately [Likely].
- Checking every triple of stored points per query is O(N^3); every pair is O(N^2) = 9·10^6 per query: too slow over 3000 calls. Using the query as one corner reduces the work to the stored points [Certain].

**Common wrong turn here:** storing points in a set, which loses duplicates.

## 2. Contract
- **Input:** `add(point)` and `count(point)` on `DetectSquares()`.
- **Output:** `count` returns the number of ways to choose three stored points that, with the query point, form an axis-aligned square of positive area; duplicates are distinct choices [Certain].
- **Edge cases the output must handle:**
  - zero-area "squares" (same point repeated);
  - duplicate stored points (multiply counts);
  - no stored points.

**Common wrong turn here:** counting rectangles that are not squares.

## 3. Brute force
Keep a list of points; for a query q, try every stored point p as the diagonal opposite (|dx| = |dy| > 0) and count the stored points equal to the other two corners by scanning the list. Time O(N^2) per query, space O(N) [Certain].

**Common wrong turn here:** requiring the query to be added first.

## 4. Target complexity
O(D) per query, D = number of distinct stored points (or the points sharing the query's x) [Certain].

**Common wrong turn here:** keeping the O(N^2) pair scan and hoping the 3000-call limit saves it.

## 5. Redundancy
> Scanning the list for the two remaining corners repeats the same lookups, though a counter of points answers each corner in O(1), so each diagonal candidate costs one multiplication.

**Common wrong turn here:** "scans repeat" without a counter keyed by coordinates.

## 6. Tool and invariant
> A counter of stored points; for a query (x, y), every distinct stored point (px, py) with `|px − x| = |py − y| > 0` is a diagonal, contributing `cnt[(px, py)] · cnt[(x, py)] · cnt[(px, y)]`.

**Common wrong turn here:** allowing `px == x`, which yields zero-area shapes.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `add`: `cnt[(x, y)] += 1`.
2. `count(x, y)`: sum the product over distinct diagonal points.
3. Return the sum.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["DetectSquares", "add", "add", "add", "count", "count", "add", "count"], args = [[], [[3, 10]], [[11, 2]], [[3, 2]], [[11, 10]], [[14, 8]], [[11, 2]], [[11, 10]]]` | `[None, None, None, None, 1, 0, None, 2]` | the ordinary case with a duplicate |
| `ops = ["DetectSquares", "count"], args = [[], [[0, 0]]]` | `[None, 0]` | nothing stored |
| `ops = ["DetectSquares", "add", "add", "add", "count"], args = [[], [[0, 0]], [[0, 1]], [[1, 0]], [[1, 1]]]` | `[None, None, None, None, 1]` | a unit square |
| `ops = ["DetectSquares", "add", "add", "add", "add", "count"], args = [[], [[0, 0]], [[0, 0]], [[0, 1]], [[1, 0]], [[1, 1]]]` | `[None, None, None, None, None, 2]` | duplicates multiply |
| `ops = ["DetectSquares", "add", "add", "add", "count"], args = [[], [[1, 1]], [[1, 1]], [[1, 1]], [[1, 1]]]` | `[None, None, None, None, 0]` | zero area |

**Common wrong turn here:** no zero-area test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the first test's points and the square.
- **At step 5:** the real algorithmic difficulty. The query plus a diagonal point fixes the square; count the other two corners with a counter.
- **At step 7:** an implementation problem. Require a non-zero side; multiply three counts.
