# Pattern 11: model 7-step loop

[Pattern 11](https://takeuforward.org/practice/dsa/pattern-11?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward, Striver A2Z item) · Day 2, optional · Tools allowed: Days 1 to 2 (loops and string building from the Python fluency course).

This page returns the pattern as a list of row strings, which is the same logic as printing each row; the site's own output format, separators and limits were not checked [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 100 [Unclear].
- The output itself has Θ(n²) characters, so no algorithm is faster than Θ(n²); the work is getting the count formulas right [Certain].

**Common wrong turn here:** looking for a clever algorithm; the difficulty is the index arithmetic, not speed.

## 2. Contract
- **Input:** n.
- **Output:** a 0-1 triangle: row i holds i alternating digits starting with 1 on odd rows and 0 on even rows, separated by spaces; rows carry no trailing spaces [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - n = 2 (the first case where the shape shows);
  - the widest row and the narrowest row.

**Common wrong turn here:** starting every row with 1.

## 3. Brute force
Fill a grid cell by cell: token (r, c) for c ≤ r (0-based) is 1 when r + c is even, else 0; then join each row and strip trailing spaces. Time O(n²), space O(n²) [Certain].

**Common wrong turn here:** mixing 0-based and 1-based row numbers between the rule and the loop.

## 4. Target complexity
O(n²) time, the size of the output [Certain].

**Common wrong turn here:** trying to beat O(n²), which the output size forbids.

## 5. Redundancy
> Testing every cell with a coordinate rule spends a branch on each character, though each row is just a few runs of identical or consecutive characters whose lengths are simple functions of the row number.

**Common wrong turn here:** writing nested loops that print one character at a time with ad hoc conditions.

## 6. Tool and invariant
> For each row, compute the run lengths from the row number and build the row from them: row i is the digits `(i + j + 1) % 2` for j = 0 … i − 1 joined by spaces.

**Common wrong turn here:** alternating across the whole triangle instead of restarting per row.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Write the run lengths of row i as formulas of i and n, and check them on rows 1 and n.
2. Build each row from those runs.
3. Return the rows.

| Input | Expected | What it catches |
|---|---|---|
| `n = 1` | `['1']` | smallest input |
| `n = 2` | `['1', '0 1']` | first case with structure |
| `n = 3` | `['1', '0 1', '1 0 1']` | the ordinary case |
| `n = 4` | `['1', '0 1', '1 0 1', '0 1 0 1']` | even size |

**Common wrong turn here:** testing only n = 3, which hides off-by-one errors at the edges.

## If you got stuck
- **At step 3:** a comprehension gap. Draw n = 3 on squared paper and number the rows and columns.
- **At step 5:** the real algorithmic difficulty here is small: name the runs in one row.
- **At step 7:** an implementation problem. Check the formulas on the first and last rows before coding.
