# Find Peak Element - II: model 7-step loop

[Find a Peak Element II (LeetCode 1901, Striver A2Z item)](https://leetcode.com/problems/find-a-peak-element-ii/) · Day 10, optional · Tools allowed: Days 1 to 10 (binary search on boundaries, Day 10)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ m, n ≤ 500; adjacent cells differ; the border is −1 [Likely].
- Scanning is O(m · n); binary search over columns with a column maximum is O(m log n) [Certain].

**Common wrong turn here:** a greedy climb from one cell, which can take O(m · n) steps.

## 2. Contract
- **Input:** `mat`.
- **Output:** any [i, j] whose value is strictly greater than its four neighbours [Certain].
- **Edge cases the output must handle:**
  - one cell;
  - one row;
  - peak on the border.

**Common wrong turn here:** requiring the global maximum.

## 3. Brute force
Scan all cells and return the first peak. Time O(m · n), space O(1) [Certain].

**Common wrong turn here:** checking only two neighbours.

## 4. Target complexity
O(m log n) [Certain].

**Common wrong turn here:** climbing greedily (correct but slower in the worst case).

## 5. Redundancy
> Scanning every cell ignores that the maximum of a column is greater than its vertical neighbours, so only its horizontal neighbours decide which half of the columns still holds a peak.

**Common wrong turn here:** not naming the column maximum.

## 6. Tool and invariant
> Keep columns [lo, hi] containing a peak: take the row r of the maximum in column mid; if mat[r][mid + 1] is larger, a peak exists in (mid, hi], else in [lo, mid].

**Common wrong turn here:** comparing with a random row instead of the column maximum.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. lo, hi = 0, n − 1.
2. Find the column maximum at mid and compare with its right neighbour.
3. Return [r, lo] when lo == hi, with r the column maximum's row.

| Input | Expected | What it catches |
|---|---|---|
| `mat = [[1, 4], [3, 2]]` | `[0, 1]` | the ordinary case ([1, 0] also accepted) |
| `mat = [[10, 20, 15], [21, 30, 14], [7, 16, 32]]` | `[1, 1]` | several peaks |
| `mat = [[7]]` | `[0, 0]` | one cell |
| `mat = [[1, 2, 3]]` | `[0, 2]` | one row |

**Common wrong turn here:** no single-row test.

## If you got stuck
- **At step 3:** a comprehension gap. Mark every peak of the second test.
- **At step 5:** the real algorithmic difficulty. Why is a column maximum already bigger than its vertical neighbours?
- **At step 7:** an implementation problem. Compare against the right neighbour of the column maximum.
