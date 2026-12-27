# Find row with maximum 1's: model 7-step loop

[Find row with maximum 1's (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/find-row-with-maximum-1's?category=2d-arrays&source=strivers-a2z-dsa-sheet) · Day 10, optional · Tools allowed: Days 1 to 10 (binary search on boundaries, Day 10)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: each row is sorted (0s then 1s); return the index of the first row with the most 1s, or −1 if the matrix has no 1; signature `rowWithMax1s(self, mat)` [Unclear].

## 1. Constraints
- 1 ≤ n, m ≤ 100 or so [Unclear].
- Binary search per row is O(n log m); the staircase walk is O(n + m) [Certain].

**Common wrong turn here:** counting every cell, O(n · m).

## 2. Contract
- **Input:** `mat` of 0s and 1s with sorted rows.
- **Output:** the first row index with the maximum count of 1s, or −1 [Certain].
- **Edge cases the output must handle:**
  - no 1 anywhere (−1);
  - ties (first row wins);
  - a full row of 1s.

**Common wrong turn here:** returning the last row among ties.

## 3. Brute force
Count the 1s in every row. Time O(n · m), space O(1) [Certain].

**Common wrong turn here:** returning the count instead of the index.

## 4. Target complexity
O(n log m) or O(n + m) [Certain].

**Common wrong turn here:** nothing better than O(n + m) in general.

## 5. Redundancy
> Counting every cell ignores that each row is sorted, so the first 1 (a lower bound of 1) gives its count with a binary search.

**Common wrong turn here:** not naming the per-row lower bound.

## 6. Tool and invariant
> count(row) = m − (first index of 1 in row); keep the row with the strictly largest count seen so far.

**Common wrong turn here:** updating on equal counts, which picks a later row.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. best = 0, ans = −1.
2. For each row, binary search the first 1; update only on a strictly larger count.
3. Return ans.

| Input | Expected | What it catches |
|---|---|---|
| `mat = [[0, 0, 1], [0, 1, 1], [0, 0, 0]]` | `1` | the ordinary case |
| `mat = [[0, 0], [0, 0]]` | `-1` | no 1 |
| `mat = [[0, 1], [0, 1]]` | `0` | tie |
| `mat = [[1, 1, 1]]` | `0` | full row |

**Common wrong turn here:** no tie test.

## If you got stuck
- **At step 3:** a comprehension gap. Count the 1s per row in the first test.
- **At step 5:** the real algorithmic difficulty. How does sortedness give a row's count quickly?
- **At step 7:** an implementation problem. Strictly greater updates only.
