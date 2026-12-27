# Pattern 19: model 7-step loop

[Pattern 19](https://takeuforward.org/practice/dsa/pattern-19?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward, Striver A2Z item) · Day 2, optional · Tools allowed: Days 1 to 2 (loops and string building from the Python fluency course).

This page returns the pattern as a list of row strings, which is the same logic as printing each row; the site's own output format, separators and limits were not checked [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 100 [Unclear].
- The output itself has Θ(n²) characters, so no algorithm is faster than Θ(n²); the work is getting the count formulas right [Certain].

**Common wrong turn here:** looking for a clever algorithm; the difficulty is the index arithmetic, not speed.

## 2. Contract
- **Input:** n.
- **Output:** a symmetric void of 2n rows: the top half shrinks from 2n stars with no gap to 1 + gap + 1, the bottom half grows back; rows carry no trailing spaces [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - n = 2 (the first case where the shape shows);
  - the widest row and the narrowest row.

**Common wrong turn here:** a gap of 2r − 1 spaces.

## 3. Brute force
Fill a grid cell by cell: cell (r, c) of the 2n × 2n grid is a star when its distance from the nearer side is below the row's star count; then join each row and strip trailing spaces. Time O(n²), space O(n²) [Certain].

**Common wrong turn here:** mixing 0-based and 1-based row numbers between the rule and the loop.

## 4. Target complexity
O(n²) time, the size of the output [Certain].

**Common wrong turn here:** trying to beat O(n²), which the output size forbids.

## 5. Redundancy
> Testing every cell with a coordinate rule spends a branch on each character, though each row is just a few runs of identical or consecutive characters whose lengths are simple functions of the row number.

**Common wrong turn here:** writing nested loops that print one character at a time with ad hoc conditions.

## 6. Tool and invariant
> For each row, compute the run lengths from the row number and build the row from them: top row r (0-based) is `"*" * (n - r) + " " * (2 * r) + "*" * (n - r)`; bottom row r is `"*" * (r + 1) + " " * (2 * (n - r - 1)) + "*" * (r + 1)`.

**Common wrong turn here:** a single middle row instead of the two identical middle rows of this version.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Write the run lengths of row i as formulas of i and n, and check them on rows 1 and n.
2. Build each row from those runs.
3. Return the rows.

| Input | Expected | What it catches |
|---|---|---|
| `n = 1` | `['**', '**']` | smallest input |
| `n = 2` | `['****', '*  *', '*  *', '****']` | first case with structure |
| `n = 3` | `['******', '**  **', '*    *', '*    *', '**  **', '******']` | the ordinary case |
| `n = 4` | `['********', '***  ***', '**    **', '*      *', '*      *', '**    **', '***  ***', '********']` | even size |

**Common wrong turn here:** testing only n = 3, which hides off-by-one errors at the edges.

## If you got stuck
- **At step 3:** a comprehension gap. Draw n = 3 on squared paper and number the rows and columns.
- **At step 5:** the real algorithmic difficulty here is small: name the runs in one row.
- **At step 7:** an implementation problem. Check the formulas on the first and last rows before coding.
