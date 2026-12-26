# Coverage lesson: matrices and simulation

*New (Dec 2026). Covers the matrix problems in NeetCode 150 (Rotate Image, Spiral Matrix, Set Matrix Zeroes, Plus One) and Striver A2Z's array step (rotate by 90 degrees, spiral traversal, set matrix zeroes). No lesson day teaches these: each one is index arithmetic plus one invariant, using only Days 2 to 6. Attempt each "Before you read" box first.*

A matrix problem looks like a new topic but rarely is. Write down where a cell goes or what a pointer means, and the loop follows. The mistakes are almost always off-by-one at a boundary, so the attack inputs below matter more than usual.

## 1. Where does a cell go?

> **Before you read.** In an n x n matrix rotated 90 degrees clockwise, where does the cell at row r, column c end up?

Work it out on a 3 x 3 grid: the top row becomes the right column, so row 0 goes to column n - 1, and column c of the old row becomes row c. **(r, c) goes to (c, n - 1 - r).** Two cheaper moves compose to the same map:

- **Transpose**: (r, c) to (c, r).
- **Reverse each row**: (r, c) to (r, n - 1 - c).

Transpose then reverse sends (r, c) to (c, r) then to (c, n - 1 - r): exactly the rotation. Both moves are in place (swaps), so the rotation needs O(1) extra space. Counterclockwise is the other order: reverse each row first, then transpose.

```python
def rotate(m):
    """Rotate an n x n matrix 90 degrees clockwise, in place."""
    n = len(m)
    for r in range(n):
        for c in range(r + 1, n):          # only above the diagonal, or every pair swaps twice
            m[r][c], m[c][r] = m[c][r], m[r][c]
    for row in m:
        lo, hi = 0, n - 1                  # Day 4: converging two pointers
        while lo < hi:
            row[lo], row[hi] = row[hi], row[lo]
            lo += 1; hi -= 1
    return m
```

The trap is `range(n)` instead of `range(r + 1, n)` in the transpose: every pair is swapped twice and the matrix comes back unchanged. Attack inputs: 1 x 1, 2 x 2, and a 3 x 3 with distinct values so a wrong cell is visible.

## 2. Spiral order: four boundaries

> **Before you read.** You walk the outer ring, then the next ring in. Which four numbers describe what is left to visit?

**Invariant:** the cells not yet visited are exactly the rectangle `top..bottom` by `left..right`. Each side you walk removes one row or column from it, so you move that boundary inward right after walking it.

```python
def spiral(m):
    out = []
    if not m or not m[0]:
        return out
    top, bottom, left, right = 0, len(m) - 1, 0, len(m[0]) - 1
    while top <= bottom and left <= right:
        for c in range(left, right + 1):
            out.append(m[top][c])
        top += 1
        for r in range(top, bottom + 1):
            out.append(m[r][right])
        right -= 1
        if top <= bottom:                  # a single remaining row was already walked left to right
            for c in range(right, left - 1, -1):
                out.append(m[bottom][c])
            bottom -= 1
        if left <= right:                  # a single remaining column was already walked top to bottom
            for r in range(bottom, top - 1, -1):
                out.append(m[r][left])
            left += 1
    return out
```

The two `if` checks are the whole difficulty. Without them a matrix with one row (or one column) left in the middle is walked twice. Attack inputs: one row `[[1, 2, 3]]`, one column `[[1], [2], [3]]`, 3 x 4 and 4 x 3. Every cell is visited once: O(rows x cols).

## 3. Markers in the matrix itself

> **Before you read.** Set Matrix Zeroes: if a cell is 0, set its whole row and column to 0. Doing it as you scan is wrong. Why? Then: where could you record "this row must be zeroed" without an extra array?

Zeroing while scanning destroys information: a 0 you just wrote looks like an original 0 and zeroes more rows. The fix with O(rows + cols) space is two sets of row and column indices (Day 3). For O(1) extra space, **use the first row and first column as the marker arrays**: `m[r][0] == 0` means row r must be zeroed, `m[0][c] == 0` means column c must be. The first row and column hold markers for everyone else, so remember separately whether they themselves contained a 0, and zero them last.

```python
def set_zeroes(m):
    R, C = len(m), len(m[0])
    row0 = any(m[0][c] == 0 for c in range(C))
    col0 = any(m[r][0] == 0 for r in range(R))
    for r in range(1, R):
        for c in range(1, C):
            if m[r][c] == 0:
                m[r][0] = 0
                m[0][c] = 0
    for r in range(1, R):                  # inner cells first, while the markers are still intact
        for c in range(1, C):
            if m[r][0] == 0 or m[0][c] == 0:
                m[r][c] = 0
    if row0:
        for c in range(C):
            m[0][c] = 0
    if col0:
        for r in range(R):
            m[r][0] = 0
    return m
```

The same idea, storing a second piece of information in a cell, solves "update every cell from its neighbours at once" (Game of Life): keep the old state in bit 0 and write the new state in bit 1 (`cell | (alive_next << 1)`), then shift every cell right in a second pass. Day 36 makes bit tricks a topic; here you need only that `x & 1` reads the old state and `x >> 1` the new one.

```python
def game_of_life(b):
    R, C = len(b), len(b[0])
    for r in range(R):
        for c in range(C):
            live = sum(b[i][j] & 1 for i in range(max(0, r - 1), min(R, r + 2))
                       for j in range(max(0, c - 1), min(C, c + 2)) if (i, j) != (r, c))
            if live == 3 or (live == 2 and b[r][c] & 1):
                b[r][c] |= 2                # bit 1: alive in the next generation
    for r in range(R):
        for c in range(C):
            b[r][c] >>= 1
    return b
```

## 4. Simulation: carry from the right

> **Before you read.** Plus One: a number is stored as a list of digits, most significant first. Add one. What happens with `[9, 9]`?

**Invariant while scanning right to left:** everything to the right of the current index is already final, and `carry` is what still has to be added here. Stop as soon as the carry is 0; if it survives past the first digit, the number grew by one digit.

```python
def plus_one(digits):
    d = digits[:]
    for i in range(len(d) - 1, -1, -1):
        if d[i] < 9:
            d[i] += 1
            return d                       # carry absorbed: everything to the left is unchanged
        d[i] = 0                           # 9 + 1: write 0, carry 1 to the left
    return [1] + d                         # all nines: one more digit
```

Attack inputs: `[0]`, `[9]`, `[9, 9]`, `[1, 2, 9]`.

## When you meet a matrix problem

1. Write the index map (where a cell goes) or the boundary invariant (what is left) before any loop.
2. Ask whether information is destroyed as you write. If so: work on a copy, record changes first and apply them second, or store old and new together in the cell.
3. Test 1 x 1, one row, one column and a non-square shape before you submit.
