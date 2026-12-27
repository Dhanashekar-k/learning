# Pattern 18: model 7-step loop

[Pattern 18](https://takeuforward.org/practice/dsa/pattern-18?category=patterns&source=strivers-a2z-dsa-sheet) (takeUforward, Striver A2Z item) · Day 2, optional · Tools allowed: Days 1 to 2 (loops and string building from the Python fluency course).

This page returns the pattern as a list of row strings, which is the same logic as printing each row; the site's own output format, separators and limits were not checked [Unclear]. Some versions separate the letters with spaces [Unclear]; the logic is the same.

## 1. Constraints
- 1 ≤ n ≤ 26 [Unclear].
- The output itself has Θ(n²) characters, so no algorithm is faster than Θ(n²); the work is getting the count formulas right [Certain].

**Common wrong turn here:** looking for a clever algorithm; the difficulty is the index arithmetic, not speed.

## 2. Contract
- **Input:** n.
- **Output:** an alpha triangle counting up to the n-th letter: row i holds the last i of the first n letters (for n = 3: C, BC, ABC) (n ≤ 26); rows carry no trailing spaces [Certain].
- **Edge cases the output must handle:**
  - n = 1;
  - n = 2 (the first case where the shape shows);
  - the widest row and the narrowest row.

**Common wrong turn here:** counting down from the n-th letter (E D C instead of C D E).

## 3. Brute force
Fill a grid cell by cell: cell (r, c) for c ≤ r holds chr(65 + n − 1 − r + c); then join each row and strip trailing spaces. Time O(n²), space O(n²) [Certain].

**Common wrong turn here:** mixing 0-based and 1-based row numbers between the rule and the loop.

## 4. Target complexity
O(n²) time, the size of the output [Certain].

**Common wrong turn here:** trying to beat O(n²), which the output size forbids.

## 5. Redundancy
> Testing every cell with a coordinate rule spends a branch on each character, though each row is just a few runs of identical or consecutive characters whose lengths are simple functions of the row number.

**Common wrong turn here:** writing nested loops that print one character at a time with ad hoc conditions.

## 6. Tool and invariant
> For each row, compute the run lengths from the row number and build the row from them: row i is `letters[n - i:n]`.

**Common wrong turn here:** starting every row at A.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Write the run lengths of row i as formulas of i and n, and check them on rows 1 and n.
2. Build each row from those runs.
3. Return the rows.

| Input | Expected | What it catches |
|---|---|---|
| `n = 1` | `['A']` | smallest input |
| `n = 2` | `['B', 'AB']` | first case with structure |
| `n = 3` | `['C', 'BC', 'ABC']` | the ordinary case |
| `n = 4` | `['D', 'CD', 'BCD', 'ABCD']` | even size |

**Common wrong turn here:** testing only n = 3, which hides off-by-one errors at the edges.

## If you got stuck
- **At step 3:** a comprehension gap. Draw n = 3 on squared paper and number the rows and columns.
- **At step 5:** the real algorithmic difficulty here is small: name the runs in one row.
- **At step 7:** an implementation problem. Check the formulas on the first and last rows before coding.
