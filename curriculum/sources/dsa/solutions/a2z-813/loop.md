# Pascal's Triangle I: model 7-step loop

[Pascal's Triangle (LeetCode 118, Striver A2Z item)](https://leetcode.com/problems/pascals-triangle/) · Day 6, optional · Tools allowed: Days 1 to 6 (prefix sums and difference arrays, Day 6; hash maps, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ numRows ≤ 30 [Likely].
- Each row from the previous one: O(numRows^2) total [Certain].

**Common wrong turn here:** computing each entry with factorials, which is slower and needs big numbers.

## 2. Contract
- **Input:** numRows.
- **Output:** the first numRows rows of Pascal's triangle [Certain].
- **Edge cases the output must handle:**
  - numRows = 1 ([[1]]);
  - numRows = 2;
  - the largest rows.

**Common wrong turn here:** returning only the last row.

## 3. Brute force
Each entry as C(r, c) computed from factorials. Time O(numRows^3) multiplications, space O(numRows^2) [Certain].

**Common wrong turn here:** 0-based versus 1-based row numbers in C(r, c).

## 4. Target complexity
O(numRows^2) [Certain].

**Common wrong turn here:** nothing faster: the output has that many numbers.

## 5. Redundancy
> Recomputing each entry from factorials ignores that every inner entry is the sum of the two entries above it, already computed in the previous row.

**Common wrong turn here:** not naming the two-above rule.

## 6. Tool and invariant
> Row r starts and ends with 1; inner entry c equals row[r − 1][c − 1] + row[r − 1][c].

**Common wrong turn here:** building row r inside row r − 1 in place and reading overwritten values.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. rows = [[1]].
2. Each new row: [1] + pairwise sums of the previous row + [1].
3. Return rows.

| Input | Expected | What it catches |
|---|---|---|
| `numRows = 5` | `[[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1]]` | the ordinary case |
| `numRows = 1` | `[[1]]` | one row |
| `numRows = 2` | `[[1], [1, 1]]` | two rows |
| `numRows = 6` | `[[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1], [1, 5, 10, 10, 5, 1]]` | two-digit entries |

**Common wrong turn here:** no one-row test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the first five rows by hand.
- **At step 5:** the real algorithmic difficulty. Where does each inner number come from?
- **At step 7:** an implementation problem. Build each row from the previous one.
