# 2352. Equal Row and Column Pairs: model 7-step loop

[LeetCode 2352](https://leetcode.com/problems/equal-row-and-column-pairs/) · Day 3, core · Tools allowed: Days 1 to 3 (hash maps, counting, canonical keys).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- The grid is n × n with n up to 200; values between 1 and 10^5 [Likely].
- Comparing every row with every column element by element is n^3 = 8·10^6 steps: it passes, but slowly in pure Python; reading the grid is n^2 = 4·10^4 [Certain].

**Common wrong turn here:** assuming the grid can be rectangular; it is square, so every row and column has the same length.

## 2. Contract
- **Input:** an n × n grid of integers.
- **Output:** the number of pairs (row r, column c) whose sequences are equal element by element, row read left to right, column top to bottom [Certain].
- **Edge cases the output must handle:**
  - n = 1: one pair, always equal;
  - duplicate rows: each duplicate row pairs separately with a matching column;
  - a grid of identical values: n^2 pairs;
  - rows that equal a column only as a set or reversed, which do not count.

**Common wrong turn here:** deduplicating rows, which undercounts when two equal rows match the same column.

## 3. Brute force
For each row r and column c, compare the n elements. Time O(n^3), space O(1) [Certain].

**Common wrong turn here:** comparing row r with column r only (the diagonal pairing), which misses every other pair.

## 4. Target complexity
O(n^2): hash each row once and each column once [Certain].

**Common wrong turn here:** thinking O(n^2) is impossible because each comparison is O(n); hashing a row is O(n) but happens only n times.

## 5. Redundancy
> The brute force compares every row with every column element by element, though each row can be turned once into a hashable key and looked up for each column.

**Common wrong turn here:** saying the waste is "comparing elements after a mismatch"; early exit helps the average but not the n^3 worst case.

## 6. Tool and invariant
> A counter from row tuples to how many rows have that exact sequence; for each column tuple, the counter's value is the number of rows equal to it, so summing those values counts every pair once.

**Common wrong turn here:** storing rows in a set, which loses how many identical rows there are.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `rows = Counter(tuple(r) for r in grid)`.
2. For each column `c` (built as a tuple, for example with `zip(*grid)`): add `rows[c]`.
3. Return the sum.

| Input | Expected | What it catches |
|---|---|---|
| `grid = [[3, 2, 1], [1, 7, 6], [2, 7, 7]]` | `1` | the ordinary case |
| `grid = [[3, 1, 2, 2], [1, 4, 4, 5], [2, 4, 2, 2], [2, 4, 2, 2]]` | `3` | duplicate rows count separately |
| `grid = [[1]]` | `1` | n = 1 |
| `grid = [[1, 1], [1, 1]]` | `4` | every row equals every column |
| `grid = [[1, 2], [3, 4]]` | `0` | no pair |

**Common wrong turn here:** using lists as dict keys (unhashable) instead of tuples.

## If you got stuck
- **At step 3:** a comprehension gap. Write column 0 of the first example as a sequence and compare it with each row by hand.
- **At step 5:** the real algorithmic difficulty. Rows are compared again and again; a canonical key (the tuple) lets you compare a column with all rows in one lookup.
- **At step 7:** an implementation problem. Build columns correctly (`zip(*grid)` gives tuples) and count rows with multiplicity.
