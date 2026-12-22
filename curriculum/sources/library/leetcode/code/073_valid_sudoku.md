# Valid Sudoku

**Difficulty:** MEDIUM
**LeetCode Link:** https://leetcode.com/problems/valid-sudoku
**Topics:** Array, Hash Table, Matrix
**Main Pattern:** One pass over the cells, three families of hash sets (row / column / box), with the box named in O(1) by `(r // 3) * 3 + c // 3`
**CSV Position:** 73
**Existing Solution Found:** No
**Existing Solution Path:** N/A
**Existing Solution Assessment:** NO_EXISTING_SOLUTION
**Needs Review:** No

---

# 1. Understand the Question

We are handed a 9 × 9 board where every cell holds either a character `'1'`–`'9'` or the
character `'.'` for empty. Return `True` if the board is *currently consistent*: no digit appears
twice in the same row, twice in the same column, or twice in the same 3 × 3 block.

The wording that changes the algorithm:

- **"Only the filled cells need to be validated."** Dots are not digits. They are skipped
  entirely — never recorded, never compared. Forgetting this is a real bug: two dots in one row
  would look like a repeat.
- **"without repetition"**, not *"contains all of 1–9"*. We test for a **duplicate**, not for
  completeness. That is why the primitive we need is set membership, and why we never care how
  many digits a row holds.
- **"A partially filled Sudoku board may be valid but not necessarily solvable."** The statement
  is defusing the biggest trap in the problem: we are *not* solving anything. No candidate
  propagation, no backtracking. A board where some empty cell provably has no legal digit is
  still `True` by this definition.
- The board is **always exactly 9 × 9** and the alphabet is fixed at ten symbols. There is no
  ragged input, no size parameter, no unexpected character.
- Cells are **characters**, not integers. There is no need to convert; `'7' == '7'` compares
  fine and hashes fine, and skipping the conversion removes a place to make a mistake on `'.'`.

What makes it interesting: it is not an algorithms problem in the asymptotic sense — the board
is a fixed size, so every reasonable solution is O(1). It is a problem about expressing three
simultaneous constraints cleanly, and about one small piece of index arithmetic that everybody
gets wrong the first time.

---

# 2. What Should I Say First in an Interview?

A natural order:

1. Restate the three rules and immediately confirm the two things the statement already answers
   — dots are ignored, and we are validating, not solving. Say them out loud anyway; it shows
   you read carefully rather than pattern-matched on the word "Sudoku".
2. Point out that all three rules have **identical shape**: "within this set of nine cells, no
   digit twice." Twenty-seven such sets.
3. Note that the board is fixed at 9 × 9, so say up front that complexity is not the interesting
   axis here — clarity and index correctness are.
4. Name the literal brute force, then the observation that upgrades it.

Something you could actually say:

> "Three rules, but they're the same rule applied to three different groupings of the same 81
> cells — nine rows, nine columns, nine boxes. And crucially it's 'no repeats', not 'all nine
> digits present', so a mostly-empty board is fine and I only ever look at filled cells.
>
> The literal version is: for each filled cell, scan its row, its column and its box for a
> second copy. That's about 27 comparisons per cell. It works, but every row gets re-read once
> per digit in it.
>
> What I'd rather do is remember what I've seen. And here's the useful structural fact — each
> cell belongs to exactly one row, exactly one column, and exactly one box. So a single visit
> to a cell can update all three memories at once, if I can work out which box it's in without
> searching. That's just index arithmetic, and it's the one part I want to get right carefully."

---

# 3. Clarifying Questions

- **Does "valid" mean "consistent right now" or "completable to a full solution"?** The statement
  answers this, but it is worth stating your reading out loud, because it is the difference
  between 20 lines of set bookkeeping and a full backtracking solver.
- Are characters guaranteed to be `'1'`–`'9'` or `'.'`, or should I reject anything else?
  (Constraints say guaranteed; ask because real input rarely is.)
- Is the board always 9 × 9? (Yes. If it were `n² × n²` the box formula generalises to
  `(r // n) * n + c // n`, which is a nice thing to mention.)
- Do you want a boolean, or the coordinates of the first violation? (A boolean here; returning
  the location is a natural extension and changes only the return statement.)
- Should I validate in place with no extra memory, or is O(1)-ish auxiliary space fine?
- Am I allowed to mutate the board? (No need to — but the answer tells you whether an
  in-place-marking trick is on the table.)

**Which constraints actually decide the algorithm:** the board size is a constant, so there is
nothing asymptotic to optimise — 81 cells is 81 cells. What the constraints *do* tell you is
that the alphabet has only nine symbols, which means the "have I seen this?" structure can be
anything: a `set`, a length-9 boolean list, or a single 9-bit integer. And since the grid
dimension is fixed at 9 = 3², the box arithmetic uses hard-coded 3s, which is exactly why
writing it in terms of `// 3` and `* 3` rather than magic offsets keeps it checkable.

---

# 4. What Should I Notice?

### Three rules with one shape

Row, column and box constraints all say: *within this group of nine cells, no digit occurs
twice*. So there is one predicate and twenty-seven groups. Recognising the uniformity is what
lets you write a single loop instead of three functions that each look slightly different.

### Every cell belongs to exactly one group of each kind

This is the pivotal observation, and it is easy to skate past. Cell `(r, c)` is in row `r`,
column `c`, and exactly one box. So the 27 constraints are really **three partitions of the same
81 cells**. Partitions are what makes a one-pass solution possible: as I visit a cell I can name
its row, its column, and its box, and update all three records — no cell is ever ambiguous or
shared between two boxes.

Contrast this with a constraint family that does *not* partition (say, "every 3 × 3 window,
sliding by one"): then a cell belongs to up to nine windows and this whole approach collapses.
The partition property is a real precondition, not a coincidence.

### "without repetition" is a membership test, not a count

We ask "have I already seen this digit in this group?" A hash set answers that in O(1). We never
need the size of a group, never need to sort, never need to count occurrences.

### The problem explicitly warns that valid ≠ solvable

Take the hint. Anything that starts eliminating candidates is solving a different problem
(that is LeetCode 37, *Sudoku Solver*).

### Fixed 9 × 9

Every solution here is O(1). Any complexity you quote should be phrased in terms of the side
length `n` to be meaningful — and you should *say* that you are doing so, otherwise "O(n²)" for
a fixed 81-cell board sounds confused rather than careful.

---

# 5. Brute-Force Approach

## Intuition

Transcribe the three rules as literally as possible. For each filled cell, look at the other
eight cells in its row, the other eight in its column, and the other eight in its 3 × 3 block;
if any of them holds the same digit, the board is invalid.

Finding the cell's block corner is done the obvious way: round the coordinates down to the
nearest multiple of 3 with `row - row % 3` and `col - col % 3`, then scan the 3 × 3 region from
there.

## Algorithm

1. For each `(row, col)` in the board:
   1. Let `digit = board[row][col]`; if it is `'.'`, skip to the next cell.
   2. Scan the row: for every `other != col`, if `board[row][other] == digit`, return `False`.
   3. Scan the column: for every `other != row`, if `board[other][col] == digit`, return `False`.
   4. Compute the block's top-left corner and scan its nine cells, skipping `(row, col)` itself;
      if any equals `digit`, return `False`.
2. If nothing triggered, return `True`.

## Python Code

```python
from typing import List


class BruteForce:
    def isValidSudoku(self, board: List[List[str]]) -> bool:
        for row in range(9):
            for col in range(9):
                digit = board[row][col]
                if digit == ".":
                    continue

                for other in range(9):
                    if other != col and board[row][other] == digit:
                        return False
                for other in range(9):
                    if other != row and board[other][col] == digit:
                        return False

                box_top = row - row % 3
                box_left = col - col % 3
                for r in range(box_top, box_top + 3):
                    for c in range(box_left, box_left + 3):
                        if (r, c) != (row, col) and board[r][c] == digit:
                            return False
        return True
```

## Time Complexity

Write `n = 9` for the side length. There are `n²` cells, and each filled cell performs `n`
comparisons for its row, `n` for its column, and `n` for its block — `3n` in total. So the
worst case (a fully filled valid board, where nothing short-circuits) is

> `n² × 3n = 3n³` comparisons = **O(n³)**, concretely 3 × 729 = **2187 character comparisons**.

Fast in absolute terms, because `n` is 9 and always will be. The point of the analysis is the
*shape*: cubic in the side length, and it is the exponent we are about to remove.

## Space Complexity

**O(1)** — a handful of loop indices and one character variable. Nothing is allocated. Note that
this is genuinely *better* than the optimal solution's space, which is unusual and worth being
honest about.

## Why This Approach Is Too Slow / Not Ideal

Three concrete complaints:

1. **Every group is re-read once per filled cell in it.** Row 4 is scanned by each of the (up to
   nine) digits sitting in row 4, so the same nine characters are read nine times. Same for
   columns and blocks. That is where the extra factor of `n` comes from.
2. **Every conflicting pair is discovered twice** — once from each end — and we only ever needed
   to notice it once.
3. **The block scan puts index arithmetic inside the hot loop.** `row - row % 3`, a nested
   double loop, and a `(r, c) != (row, col)` self-exclusion test are three separate chances to
   introduce an off-by-one, and they are re-derived 81 times. Correctness bugs in this problem
   live almost entirely in block indexing, so a design that touches it once is safer than one
   that touches it constantly.

The algorithm also never accumulates any knowledge. It answers "does anything else in my row
equal me?" from scratch, 81 times, when the answers overlap almost completely.

---

# 6. The Key Interview Step: Brute Force → Optimal

## What work is being repeated?

The scans. Concretely, on a full board every one of the 81 cells reads 27 other cells, so the
board is read 2187 times in total for 81 pieces of information. Each row's contents are
re-derived nine times, each column's nine times, each block's nine times.

The information being re-derived — "which digits are in row 4?" — is small, fixed and
monotonically growing as the scan proceeds. That is the signature of something that should be
*remembered* rather than *recomputed*.

## What information do I wish I had?

**Wish 1: "Instead of searching my row for a copy of me, I want to already know which digits my
row contains."**

That converts an O(n) search into an O(1) membership test, and it means each cell is read once
instead of `3n` times. The natural realisation is a `set` per group, filled as the scan
progresses.

Applied group by group, that gives the 27-unit version — walk each row once, each column once,
each block once, each with a fresh set:

```python
class SolutionByUnit:
    def isValidSudoku(self, board: List[List[str]]) -> bool:
        def has_repeat(cells: List[str]) -> bool:
            digits = [cell for cell in cells if cell != "."]
            return len(digits) != len(set(digits))

        for row in range(9):
            if has_repeat(board[row]):
                return False

        for col in range(9):
            if has_repeat([board[row][col] for row in range(9)]):
                return False

        for box_top in (0, 3, 6):
            for box_left in (0, 3, 6):
                cells = [
                    board[r][c]
                    for r in range(box_top, box_top + 3)
                    for c in range(box_left, box_left + 3)
                ]
                if has_repeat(cells):
                    return False

        return True
```

This is already **O(n²)**: `3n` groups of `n` cells each, so `3n² = 243` reads. A real
improvement over 2187.

But it is unsatisfying in a specific way: it traverses the board **three times with three
different index patterns**. The row loop is straightforward, the column loop transposes, and the
block loop needs two levels of block arithmetic. Three loops, three chances to write `board[c][r]`
instead of `board[r][c]`. The duplicated `has_repeat` calls also mean a violation in the last box
is only found after both full earlier passes.

**Wish 2: "Since every cell is in exactly one row, one column and one box, I want to update all
three memories during a single visit."**

Rows and columns are free — the cell's own indices name them. The only missing piece is:

> Given `(r, c)`, which of the nine boxes is it in — in O(1), with no search?

## What data structure or technique provides that?

Three lists of nine sets each, plus a formula for the box index. Deriving the formula is the part
worth doing slowly, because it is the piece of this problem people memorise instead of
understand.

**Deriving `(r // 3) * 3 + c // 3`:**

1. The nine boxes are themselves arranged in a 3 × 3 grid. So a box has two coordinates: which
   **band** of three rows it sits in, and which **stack** of three columns.
2. Cell `(r, c)` is in band `r // 3` and stack `c // 3`, each in `{0, 1, 2}`. Integer division by
   3 is exactly "which group of three does this index fall into" — rows 0, 1, 2 all give band 0;
   rows 3, 4, 5 give band 1; rows 6, 7, 8 give band 2.
3. Now flatten that 3 × 3 arrangement of boxes into a single index `0 … 8`, using the same
   row-major flattening you would use for any 2-D grid: `index = (row of the grid) × (width of
   the grid) + (column of the grid)`. The grid of boxes is 3 wide, so:

   > `box = (r // 3) * 3 + (c // 3)`

4. **Sanity-check it on the corners before writing another line.** `(0,0) → 0`; `(0,8) → 0*3 + 2
   = 2`; `(8,0) → 2*3 + 0 = 6`; `(8,8) → 2*3 + 2 = 8`; centre `(4,4) → 1*3 + 1 = 4`. Nine boxes,
   numbered left-to-right then top-to-bottom, corners at 0, 2, 6, 8. That check takes ten seconds
   and eliminates the entire class of bugs below.

**The wrong versions, and why they are wrong:**

- `r // 3 + c // 3` — drops the stride. It maps `(0, 3)` and `(3, 0)` both to 1, so two genuinely
  different boxes share a bucket. The consequence is a **false negative**: a board with a 5 at
  `(0,3)` and a 5 at `(3,0)` is perfectly valid, and this version rejects it. Because the failure
  is a wrong `False` rather than a crash, the official examples do not catch it.
- `(r // 3) * 3 + (c // 3) * 3` — multiplies the wrong term too. It only ever produces
  `{0, 3, 6}`, so three boxes share each bucket.
- `r * 3 + c` or `(r * 9 + c) // 9` — flattening the *cells* rather than the *boxes*.

**A formula-free alternative that is also fine:** key the boxes by the tuple `(r // 3, c // 3)`
in a dictionary. Same idea, nothing to get wrong arithmetically, marginally slower. If the
formula makes you nervous under pressure, this is a legitimate thing to write and say so.

## What complexity does that remove?

Each cell is now read **exactly once**, and the board is traversed **once** rather than three
times:

| Version | Board reads | Time (side length `n`) | Auxiliary space |
| ------- | ----------- | ---------------------- | --------------- |
| Per-cell rescan | 2187 | O(n³) | O(1) |
| 27 unit scans | 243 | O(n²) | O(n) per unit, reused |
| **One pass, three set families** | **81** | **O(n²)** | **O(n²)** |

The last row is not a strict improvement — it buys the minimum possible number of reads by
paying O(n²) memory (3n sets holding up to n digits each = at most 243 stored characters). For a
9 × 9 board all of these are constants; the reason to prefer the one-pass version is that it has
**one index pattern, one loop nest, and one place where the box arithmetic appears**.

---

# 7. Optimal Approach

## Core Idea

Walk the board once in reading order. For each filled cell, compute its box index, then check
whether its digit is already recorded for its row, its column or its box. If it is, a duplicate
exists and we return `False` immediately. Otherwise record it in all three and continue. If the
walk completes, the board is valid.

## Why This Works

Two directions, both easy once the partition property is stated:

- **Any `False` we return is justified.** We return `False` only after finding the current digit
  in one of its three sets. Those sets only ever contain digits from cells in the same row,
  column or box, placed at earlier positions in the scan. So there really is a second, distinct
  cell in the same group holding the same digit — a genuine rule violation.
- **Any violation is caught.** If two cells in one group hold the same digit, consider whichever
  comes later in reading order. When the scan reaches it, the earlier one has already inserted
  that digit into the shared group's set (nothing is ever removed), so the membership test fires.
  Unless, of course, the scan returned `False` even earlier — which is also the right answer.

## Invariant

**At the top of every loop iteration:**

1. `rows[i]` holds exactly the set of digits appearing in row `i` among the cells already
   visited; `cols[j]` and `boxes[b]` likewise for their groups.
2. No duplicate has been found among the visited cells — equivalently, the sub-board consisting
   of everything visited so far is valid.

Part 2 is what makes the early `return False` correct: the loop is only still running because
everything behind it is clean, so the first violation encountered is the first violation that
exists in reading order.

---

# 8. Step-by-Step Optimal Algorithm

1. Create three lists of nine empty sets: `rows`, `cols`, `boxes`. Build them with a
   comprehension — `[set() for _ in range(9)]` — never with `[set()] * 9` (see section 16).
2. For `row` in `0 … 8`, and for `col` in `0 … 8`:
   1. Read `digit = board[row][col]`.
   2. If `digit == "."`, `continue` immediately — before any set is touched.
   3. Compute `box = (row // 3) * 3 + col // 3`.
   4. If `digit` is in `rows[row]` **or** in `cols[col]` **or** in `boxes[box]`, return `False`.
   5. Otherwise add `digit` to all three sets.
3. After both loops finish without returning, return `True`.

The ordering inside step 2 is the entire correctness argument: skip dots first, check all three
memberships next, insert last.

---

# 9. Optimal Python Solution

```python
from typing import List


class Solution:
    def isValidSudoku(self, board: List[List[str]]) -> bool:
        rows = [set() for _ in range(9)]
        cols = [set() for _ in range(9)]
        boxes = [set() for _ in range(9)]

        for row in range(9):
            for col in range(9):
                digit = board[row][col]
                if digit == ".":
                    continue

                # Which 3x3 block: band index (row // 3) times the 3 blocks per
                # band, plus the stack index (col // 3). Numbers the boxes 0..8
                # in reading order.
                box = (row // 3) * 3 + col // 3

                if digit in rows[row] or digit in cols[col] or digit in boxes[box]:
                    return False

                rows[row].add(digit)
                cols[col].add(digit)
                boxes[box].add(digit)

        return True
```

---

# 10. Optimal Complexity

## Time Complexity

In terms of the side length `n` (here fixed at 9): the double loop visits each of the `n²` cells
exactly once. Per cell we do one character comparison against `'.'`, two integer divisions and a
multiply-add, then at most three set membership tests and three set inserts. Each set operation
hashes a single-character string and probes a small table, which is O(1) expected. So the work is

> **O(n²)** expected — at most 81 iterations, 243 lookups and 243 inserts.

Because the board size is a constant, the strictly correct statement for LeetCode's version is
**O(1)** — bounded by roughly 81 × 7 elementary operations regardless of input. Say both: the
`n²` framing shows you understand the structure, the `O(1)` framing shows you noticed the board
is fixed. Saying only "O(n²)" for an 81-cell board invites the question "what is n?".

The `or` chain short-circuits, so a violation in the row check skips the column and box tests —
a constant-factor detail, not a complexity one.

## Space Complexity

**O(n²)** auxiliary: `3n` sets, each holding at most `n` characters, so at most `3n² = 243`
stored references — again **O(1)** for the fixed board. No recursion, no copy of the board.

Two smaller-footprint variants worth knowing:

- Replace each set with a **9-bit integer mask**: 27 integers instead of 27 hash sets, so O(n)
  machine words. Test with `mask >> d & 1`, set with `mask |= 1 << d`. This is what you would
  write in C, and it is strictly faster, at the cost of a digit-to-index conversion.
- The brute force in section 5 uses **O(1)** space, which is genuinely less. If memory were the
  binding constraint (it is not, for 81 cells), the one-pass version is not the right answer.

---

# 11. Why Is This Optimal?

**In reads, yes, with a clean argument.** Any correct algorithm must inspect every cell. If it
never read cell `(r, c)`, an adversary could put there a digit that already occurs elsewhere in
row `r`, flipping the correct answer from `True` to `False` without changing anything the
algorithm looked at. So **Ω(n²) reads** are necessary, and this solution performs exactly `n²`
reads — the constant is 1, which cannot be beaten.

**In space, no.** The section-5 brute force uses O(1) auxiliary space against this solution's
O(n²), so this is not dominant on every axis. What it buys with that memory is the minimum
number of reads and a single index pattern. The honest summary: **this is the standard
interview-optimal solution**, optimal in reads, deliberately trading a small constant amount of
memory for a single clean traversal.

**And the whole discussion is moot asymptotically**, because the board is 9 × 9 and every
approach here is O(1). What is being assessed is whether you can factor three constraints into
one loop and get the block arithmetic right — not whether you can shave a factor of `n`.

---

# 12. Correctness Reasoning

**Soundness — it never rejects a valid board.** `return False` fires only when `digit` is present
in `rows[row]`, `cols[col]` or `boxes[box]`. By invariant (1), each of those sets contains only
digits written into that same group at strictly earlier positions in the scan. So there exists a
cell `(r', c') ≠ (row, col)` in the same group holding the same digit — a true violation of the
corresponding rule. (`(r', c')` is distinct from `(row, col)` because the current cell has not
been inserted yet; that is the reason the check must precede the insert.)

**Completeness — it never accepts an invalid board.** Suppose the board violates a rule: two
distinct cells `A` and `B` in the same group hold the same digit, with `A` earlier in reading
order. If the scan reaches `B`, then `A` was processed earlier, and since sets are never
cleared, that digit is still in the group's set — so the test at `B` fires and we return
`False`. The only way the scan fails to reach `B` is if it already returned `False` at some
earlier cell. Either way `True` is not returned.

**Skipping `'.'` is necessary and sufficient.** Necessary: a dot is not a digit, and there can be
up to nine of them in a row; recording them would make the second one look like a duplicate and
return a wrong `False` on an almost-empty board. Sufficient: the rules constrain filled cells
only, so ignoring dots cannot hide a violation between two *filled* cells.

**The box index is a correct grouping.** Two cells receive the same box index if and only if they
have the same `(r // 3, c // 3)` pair — that is, if and only if they lie in the same 3 × 3 block.
(*If*: equal pairs give equal `3a + b`. *Only if*: `3a₁ + b₁ = 3a₂ + b₂` with `b₁, b₂ ∈ {0,1,2}`
forces `b₁ = b₂` by taking both sides mod 3, hence `a₁ = a₂`.) The test harness verifies this
exhaustively over all 6561 ordered pairs of cells rather than trusting the algebra.

**Termination.** Two bounded `for` loops over fixed ranges, with the only jumps being `continue`
and `return`.

---

# 13. Edge Cases I Should Think About

| Edge Case | Example | Potential Bug | How Optimal Solution Handles It |
| --------- | ------- | ------------- | ------------------------------- |
| Completely empty board | all 81 cells `'.'` | Recording `'.'` in the sets → second dot in a row reports a duplicate | `continue` fires before any set is touched; returns `True` |
| A single digit | one `'5'` at `(4,4)` | Requiring nine digits per unit ("completeness" instead of "no repeats") | Nothing to collide with; returns `True` |
| Row duplicate at opposite ends | `'5'` at `(0,0)` and `(0,8)` | Checking only boxes — those two cells are in different boxes | `rows[0]` already holds `'5'` at the second cell |
| Column duplicate across bands | `'5'` at `(0,0)` and `(8,0)` | Same trap vertically | `cols[0]` catches it |
| Box-only duplicate | `'5'` at `(0,0)` and `(1,1)` | Omitting the box check entirely — different row *and* different column, so rows/cols both pass | `boxes[0]` holds `'5'` when `(1,1)` is reached |
| Distinct boxes that a wrong formula merges | `'5'` at `(0,3)` and `(3,0)` — a **valid** board | `r // 3 + c // 3` maps both to 1 and wrongly returns `False` | `(0,3) → 1`, `(3,0) → 3`; returns `True` |
| Bottom-right corner | `'9'` at `(8,8)` and `(7,7)` | Off-by-one in the box index → out of range or the wrong bucket | `(8,8) → 8` and `(7,7) → 8`; returns `False` |
| Valid but unsolvable | row 0 = `1..8` then `.`, with a `'9'` at `(1,8)` | "Helpfully" checking solvability and returning `False` | We only check the three stated rules; returns `True` |

---

# 14. Dry Run the Optimal Solution

Official example 2 — the same board as example 1 except `board[0][0]` is `'8'` instead of `'5'`.
The offending pair is `(0,0)` and `(2,2)`: **different row, different column, same box**, so only
the box rule can catch it. Dots are shown collapsed.

| cell | digit | box | check against | result |
| ---- | ----- | --: | ------------- | ------ |
| (0,0) | `8` | 0 | `rows[0]={}`, `cols[0]={}`, `boxes[0]={}` | add → `boxes[0]={8}` |
| (0,1) | `3` | 0 | `rows[0]={8}`, `cols[1]={}`, `boxes[0]={8}` | add → `boxes[0]={8,3}` |
| (0,2)–(0,3) | `.` | — | — | `continue` |
| (0,4) | `7` | 1 | `rows[0]={8,3}`, `cols[4]={}`, `boxes[1]={}` | add → `boxes[1]={7}` |
| (0,5)–(0,8) | `.` | — | — | `continue` |
| (1,0) | `6` | 0 | `cols[0]={8}`, `boxes[0]={8,3}` | add → `boxes[0]={8,3,6}` |
| (1,3) | `1` | 1 | `boxes[1]={7}` | add → `boxes[1]={7,1}` |
| (1,4) | `9` | 1 | `cols[4]={7}`, `boxes[1]={7,1}` | add → `boxes[1]={7,1,9}` |
| (1,5) | `5` | 1 | `boxes[1]={7,1,9}` | add → `boxes[1]={7,1,9,5}` |
| (2,0) | `.` | — | — | `continue` |
| (2,1) | `9` | 0 | `rows[2]={}`, `cols[1]={3}`, `boxes[0]={8,3,6}` | add → `boxes[0]={8,3,6,9}` |
| (2,2) | `8` | 0 | `rows[2]={9}` no, `cols[2]={}` no, **`boxes[0]` contains `8`** | **return `False`** |

Note that at `(2,2)` both the row set and the column set are clean — this board is only invalid
because of the box rule, which is exactly why forgetting `boxes` still passes many test boards.

---

# 15. How I Would Explain This While Coding

> "The three rules are the same rule over three different groupings of the same cells, so I'd
> like one loop rather than three. The fact that makes that possible is that each cell sits in
> exactly one row, exactly one column and exactly one box — the groupings are partitions — so a
> single visit can update all three records.
>
> I'll keep three lists of nine sets. Rows and columns index themselves. For the box, the nine
> blocks form their own 3 × 3 grid: the band is `row // 3`, the stack is `col // 3`, and I
> flatten that pair row-major, so `box = (row // 3) * 3 + col // 3`. Quick check: top-left is 0,
> top-right is 2, bottom-left is 6, bottom-right is 8. Good.
>
> Then the loop body is: skip dots first — they aren't digits and two dots in a row would look
> like a repeat. Then check all three sets *before* inserting anything, because if I insert into
> `rows[row]` first, the very next line finds the digit I just put there and I'd reject every
> board. If any of the three already has it, return `False`. Otherwise add it to all three.
>
> Every cell is read exactly once, so that's 81 reads with a handful of O(1) set operations
> each. The board is fixed size, so it's O(1) overall; in terms of a side length `n` it's O(n²)
> time and O(n²) space. And to be clear about scope: this says the board is consistent right
> now, not that it can be completed — the problem explicitly says a valid board might not be
> solvable."

---

# 16. How I Should Code It in an Interview

1. Allocate the three families first and say what they mean out loud: *"nine sets, one per row;
   `rows[i]` will hold the digits I've seen so far in row `i`."*
2. Write the box formula on the board and **check the four corners before using it**. Ten
   seconds spent here removes the most likely bug in your solution.
3. Write the double loop, read the digit into a named variable, and handle `'.'` first.

Order-of-operations traps to call out explicitly:

> **`[set() for _ in range(9)]`, never `[set()] * 9`.** The second form creates nine references
> to *one* set. Every cell then collides with every other cell, and almost every board reports
> `False`. It does not raise; it just quietly makes the answer wrong, and it looks fine on the
> page. This is the single most Python-specific bug in the problem, and it applies equally to
> `[[]] * 9` and `[{}] * 9`.

> **`continue` on `'.'` before touching any set.** If a dot reaches the membership test, the
> second dot in any row returns `False` — so an empty board, the easiest possible input, fails.

> **Check all three sets before inserting into any of them.** Insert-then-check always finds the
> digit you just inserted and returns `False` for every filled cell. Same shape of trap as
> "look up the complement before inserting" in Two Sum: the current element must not be allowed
> to match itself.

> **Insert into all three, not just the one that was checked.** A common half-bug is checking
> `rows`, `cols`, `boxes` but only updating `rows` and `cols` — the box constraint then never
> fires, and the official example 1 still passes.

4. Compare characters directly. Do not call `int(digit)` — it is unnecessary work and it throws
   on `'.'` if you ever move the conversion above the dot check.
5. `return True` after both loops, not inside them.
6. State the complexity in both framings (O(1) for the fixed board, O(n²) in the side length) and
   say explicitly that this validates the current board and does not test solvability. Both
   sentences are things interviewers listen for.

---

# 17. Test Cases I Should Run Before Saying "Done"

```text
board = the official example 1 (valid partially-filled board)
Expected: True
Baseline. Catches a solution that checks for completeness (all nine digits present) rather than
for repeats — that version returns False here.
```

```text
board = the official example 2 (example 1 with board[0][0] changed to '8')
Expected: False
The two 8s are at (0,0) and (2,2): different row, different column, same box. This is the only
one of the three rules that can catch it, so it is the test that proves the box check works.
```

```text
board = all 81 cells '.'
Expected: True
Catches recording '.' in the sets, and catches any code that requires a unit to be non-empty.
```

```text
board = '5' at (0,3) and '5' at (3,0), everything else '.'
Expected: True
Catches the wrong box formula `row // 3 + col // 3`, which maps both cells to bucket 1 and
returns False on a perfectly valid board. The official examples do not catch this.
```

```text
board = '9' at (8,8) and '9' at (7,7), everything else '.'
Expected: False
The last box. Catches an off-by-one or an out-of-range box index at the bottom-right corner,
and confirms the box numbering reaches 8.
```

```text
board = row 0 holds '1'..'8' in columns 0..7 with (0,8) empty, plus '9' at (1,8)
Expected: True
Valid by the three rules but impossible to complete — (0,8) would have to be 9 and column 8
already has one. Catches a solution that "helpfully" tests solvability.
```

---

# 18. Common Interview Mistakes

- **`[set()] * 9`** — nine aliases of a single set. Silent, and it breaks everything.
- **Forgetting the box check entirely.** Rows and columns alone pass many boards, including some
  hand-made test cases; the giveaway input is two equal digits at `(0,0)` and `(1,1)`.
- **`row // 3 + col // 3` for the box index.** Collides distinct boxes and produces wrong
  `False` results on valid boards — a bug that survives both official examples.
- **Treating `'.'` as a value.** The empty board becomes invalid.
- **Inserting before checking**, which makes every filled cell conflict with itself.
- **Checking for completeness instead of repetition** — verifying that each unit contains all of
  `1`–`9` rejects every partially filled board.
- **Trying to solve the puzzle.** Backtracking here is a large amount of unnecessary code that
  answers a different question, and the statement warns against it in a dedicated sentence.
- **Transposition slips** — `board[col][row]` instead of `board[row][col]` in the column pass.
  This is a hazard of the 27-unit version specifically; the one-pass version never transposes,
  which is one more reason to prefer it.
- **Saying "O(1)" with no explanation, or "O(n²)" with no definition of `n`.** Say which framing
  you are using and why; the board being a fixed 9 × 9 is the whole reason both are defensible.

---

# 19. Pattern Recognition

## Main Pattern

**One pass with several simultaneous "seen" sets — one set per equivalence class, per constraint
family — where each element's class is computable in O(1) from its position.**

## What clues should make me think of it?

- Several constraints that each **partition the same elements** into groups, with the same
  predicate applied inside every group.
- Each element belongs to **exactly one** group per family — that is the precondition. If an
  element could belong to several groups of the same family, one visit cannot serve them all.
- The predicate is **"has this been seen before in my group?"**, i.e. membership, not counting,
  ordering or aggregation.
- The group identifier is a **cheap function of the element's coordinates** — `r`, `c`,
  `(r//3)*3 + c//3`, `r + c`, `r - c`. Being able to *name* the group in O(1) is what turns three
  passes into one.

## When should I NOT use this pattern?

- **When the groups overlap rather than partition**, e.g. every sliding 3 × 3 window. Then a cell
  belongs to many groups per family and a single visit cannot update them all in O(1).
- **When you need to construct rather than validate.** Sudoku *Solver* uses the same three set
  families, but they must support **removal** on backtracking, and the search order matters more
  than the checking does.
- **When the constraint needs more than membership** — "at most two of any digit", "digits must
  sum to 45" — then you need counters or sums, not sets. (A `Counter` is the natural upgrade.)

## Related pattern

**N-Queens (51)** is the clearest cousin: rows are trivially distinct, and the two diagonal
families are named in O(1) by `r + c` (anti-diagonal) and `r - c` (main diagonal), then held in
sets exactly as here. If you understand why `(r//3)*3 + c//3` names a box, you understand why
`r + c` names a diagonal — both are "give each group a cheap integer identity".
**Sudoku Solver (37)** reuses this code as the feasibility test inside a backtracking search.
**Contains Duplicate (217)** is the one-dimensional kernel: a single set, a single group.

---

# 20. Interview Follow-Ups

**"Now solve the board."**
LeetCode 37. Keep the same three set families, but maintain them incrementally: on placing a
digit, add to all three; on backtracking, remove from all three. Choose the empty cell with the
fewest candidates first (most-constrained-variable heuristic) — that alone is the difference
between milliseconds and minutes.

**"Return the coordinates of the first violation instead of a boolean."**
Only the return statement changes; the scan already stops at the first violation in reading
order, which the invariant makes precise.

**"Generalise to an `n² × n²` Sudoku."**
Everything survives. The box index becomes `(r // n) * n + c // n`, and there are `n²` groups per
family. Time O(n⁴) in `n` — i.e. still one pass over all `n⁴` cells.

**"Do it with less memory."**
Twenty-seven integers used as 9-bit masks: `bit = 1 << (ord(digit) - ord('1'))`, test with
`if mask & bit: return False`, then `mask |= bit`. O(n) machine words instead of O(n²) hash-set
slots, and considerably faster in practice.

**"Validate a stream of cell updates instead of a whole board."**
Keep the three families alive between calls; each update is O(1). Overwriting a cell means
removing the old digit from three sets before adding the new one — which is exactly why sets
(with cheap removal) are a better long-term choice than bitmask-free counters here.

**"Also validate the two long diagonals (Sudoku-X)."**
Two more sets; a cell joins the first when `r == c` and the second when `r + c == 8`. Note that
these are *not* a partition — most cells are in neither — but the pattern still works because
each cell is in at most one of each.

**"Can you parallelise it?"**
The 27 units are independent, so the unit-scan version is embarrassingly parallel. At 81 cells
the coordination cost dwarfs the work; worth saying, worth not doing.

---

# 21. Alternative Optimal Approach

**One set holding encoded keys instead of three lists of sets.**

Rather than three parallel structures, tag each observation with what kind of constraint it
belongs to and drop all of them into a single set:

```python
from typing import List


class SolutionOneSet:
    def isValidSudoku(self, board: List[List[str]]) -> bool:
        seen = set()

        for row in range(9):
            for col in range(9):
                digit = board[row][col]
                if digit == ".":
                    continue

                box = (row // 3) * 3 + col // 3
                keys = (("row", row, digit), ("col", col, digit), ("box", box, digit))

                for key in keys:
                    if key in seen:
                        return False
                seen.update(keys)

        return True
```

- Same **O(n²)** time and **O(n²)** space, same single pass, same box formula.
- **Advantage:** there is only one container, so the `[set()] * 9` aliasing trap cannot happen,
  and adding a fourth constraint family (diagonals, say) is one more tuple rather than one more
  list.
- **Disadvantage:** it allocates three tuples per filled cell and hashes three-element keys
  instead of one-character strings, so it is measurably slower. And the tag is a *string
  literal* — a typo like `"rows"` in one place and `"row"` in another creates two independent
  namespaces and silently accepts invalid boards, whereas a mistyped list name raises
  `NameError`. Trading a loud failure for a silent one is usually a bad trade.

There is also the well-known ultra-terse variant that builds every key in a single comprehension
and compares `len(set(keys))` to `len(keys)`. It is fun to read and a poor interview answer: it
always scans the whole board with no early exit, allocates a list of up to 243 keys, and gives
you nowhere to put a breakpoint.

Prefer the three-list version in an interview — it names its structures after the three rules,
which makes the code self-explaining while you talk.

---

# 22. 30-Second Revision Notes

## 30-Second Cheat Sheet

**Pattern:** One pass, three families of "seen" sets (row / column / box), group named in O(1)
**Brute Force:** For every filled cell, rescan its row, its column and its 3 × 3 block
**Brute Time:** O(n³) in the side length — 3 × 729 = 2187 comparisons for a full board
**Bottleneck:** Each group is re-read once per digit in it; each conflicting pair is found twice
**Key Insight:** Rows, columns and boxes are three *partitions* of the same 81 cells, so one
visit per cell can serve all three constraints — provided the box can be named without searching
**Optimal Algorithm:** Scan in reading order; skip `'.'`; `box = (row // 3) * 3 + col // 3`;
check all three sets, then insert into all three
**Optimal Time:** O(n²) = 81 reads; O(1) for the fixed 9 × 9 board
**Optimal Space:** O(n²) = at most 243 stored characters; O(1) for the fixed board
**Invariant:** Each set holds exactly the digits seen so far in its group, and everything already
visited is valid
**Main Edge Case:** All-dots board → `True`; and `'5'` at `(0,3)` with `'5'` at `(3,0)` → `True`,
which the wrong box formula rejects
**Main Coding Trap:** `[set() for _ in range(9)]` not `[set()] * 9`; skip `'.'` first; check all
three **before** inserting into any

---

# 23. Existing Solution Audit

**Assessment: `NO_EXISTING_SOLUTION`.**

The repository holds only the problem-list CSV files — no source directories, no `.py`
implementations, no notebooks. Searching by title, by the LeetCode slug (`valid-sudoku`), by
problem number and by normalised filename returned nothing.

If an implementation appears here later, the four things to check it against are: (a) is the box
index `(r // 3) * 3 + c // 3` and not `r // 3 + c // 3` — test with a valid board holding one
digit at `(0,3)` and the same digit at `(3,0)`; (b) are the nine sets built with a comprehension
rather than `[set()] * 9`; (c) is `'.'` skipped before any set is touched — test with a fully
empty board; and (d) does it check all three constraints *before* inserting, and insert into all
three afterwards.
