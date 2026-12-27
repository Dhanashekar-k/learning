# 36. Valid Sudoku: solutions

[LeetCode 36](https://leetcode.com/problems/valid-sudoku/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** For each filled cell, look for the same digit in the other cells of its row, column and box.

**Complexity.** Time O(n^3) in the side length (about 81 × 24 comparisons), space O(1) [Certain].

```python
class Solution:
    def isValidSudoku(self, board: List[List[str]]) -> bool:
        for r in range(9):
            for c in range(9):
                d = board[r][c]
                if d == ".":
                    continue
                for k in range(9):
                    if k != c and board[r][k] == d:
                        return False
                    if k != r and board[k][c] == d:
                        return False
                br, bc = r // 3 * 3, c // 3 * 3
                for i in range(br, br + 3):
                    for j in range(bc, bc + 3):
                        if (i, j) != (r, c) and board[i][j] == d:
                            return False
        return True
```

## Approach 1: One pass with 27 sets
**Idea.** One set per row, column and box; each filled cell is tested against its three sets and then added. Sets are taught on Day 3; grid indexing in the Day 7 coverage lesson.

**Why it works.** Invariant: after visiting a set of cells, `rows[r]` holds the digits seen in row r (likewise for columns and boxes). A repeat is detected exactly at the second occurrence of a digit within a unit, and the box formula maps the nine cells of each box to one index [Certain].

**Complexity.** Time O(n^2) in the side length (81 cells), space O(n^2) [Certain].

```python
class Solution:
    def isValidSudoku(self, board: List[List[str]]) -> bool:
        rows = [set() for _ in range(9)]
        cols = [set() for _ in range(9)]
        boxes = [set() for _ in range(9)]
        for r in range(9):
            for c in range(9):
                d = board[r][c]
                if d == ".":
                    continue
                b = (r // 3) * 3 + c // 3
                if d in rows[r] or d in cols[c] or d in boxes[b]:
                    return False
                rows[r].add(d)
                cols[c].add(d)
                boxes[b].add(d)
        return True
```

## Approach 2: One set of tagged keys
**Idea.** A single set holding tuples such as `("r", r, d)`, `("c", c, d)` and `("b", r // 3, c // 3, d)`; a key already present means a repeat.

**Why it works.** Each tuple names one (unit, digit) pair, so a duplicate tuple is exactly a digit repeated in a unit [Certain].

**Complexity.** Time O(n^2), space O(n^2) [Certain]. Compact; slightly slower because of tuple hashing.

```python
class Solution:
    def isValidSudoku(self, board: List[List[str]]) -> bool:
        seen = set()
        for r in range(9):
            for c in range(9):
                d = board[r][c]
                if d == ".":
                    continue
                keys = (("r", r, d), ("c", c, d), ("b", r // 3, c // 3, d))
                if any(k in seen for k in keys):
                    return False
                seen.update(keys)
        return True
```

## Approach 3: Bitmasks per unit
**Idea.** Replace each set with a 9-bit integer; digit d is bit d − 1. Bit operations are taught on Day 36.

**Why it works.** A bit already set in a unit's mask means the digit was seen in that unit; OR-ing records it [Certain].

**Complexity.** Time O(n^2), space O(n) integers [Certain]. The representation a sudoku solver would use, because masks can be combined with `|` and `&` in O(1).

```python
class Solution:
    def isValidSudoku(self, board: List[List[str]]) -> bool:
        rows, cols, boxes = [0] * 9, [0] * 9, [0] * 9
        for r in range(9):
            for c in range(9):
                d = board[r][c]
                if d == ".":
                    continue
                bit = 1 << (int(d) - 1)
                b = (r // 3) * 3 + c // 3
                if (rows[r] | cols[c] | boxes[b]) & bit:
                    return False
                rows[r] |= bit
                cols[c] |= bit
                boxes[b] |= bit
        return True
```

## Interview choice
Approach 1 [Likely]: it reads like the rules. Say the box formula aloud, and mention Approach 3 as what a solver (LeetCode 37) would use.
