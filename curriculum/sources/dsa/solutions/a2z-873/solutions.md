# Sudoku Solver: solutions

[Sudoku Solver (LeetCode 37, Striver A2Z item)](https://leetcode.com/problems/sudoku-solver/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

The checker returns the board after the call. Random tests remove cells from known valid grids, so the solution may not be unique; any valid completion that keeps the given digits is accepted.

## Brute force
**Idea.** Reading-order backtracking with scans.

**Complexity.** Time exponential, space O(81) [Certain].

```python
class Solution:
    def solveSudoku(self, board: List[List[str]]) -> None:
        def ok(r, c, d):
            for i in range(9):
                if board[r][i] == d or board[i][c] == d:
                    return False
            br, bc = 3 * (r // 3), 3 * (c // 3)
            return all(board[br + i][bc + j] != d for i in range(3) for j in range(3))

        def go(k):
            if k == 81:
                return True
            r, c = divmod(k, 9)
            if board[r][c] != ".":
                return go(k + 1)
            for d in "123456789":
                if ok(r, c, d):
                    board[r][c] = d
                    if go(k + 1):
                        return True
                    board[r][c] = "."
            return False

        go(0)
```

## Approach 1: Constraint sets and the most constrained cell
**Idea.** O(1) legality checks and a smart cell order. Backtracking with pruning is taught on Day 20.

**Why it works.** The three sets hold exactly the digits placed in each row, column and box, so the allowed digits of a cell are those in none of them. Filling a cell with the fewest options first never removes a solution, it only changes the order of the search; any branch with a cell that has zero options is dead [Certain].

**Complexity.** Time exponential in the worst case, space O(81) [Certain].

```python
class Solution:
    def solveSudoku(self, board: List[List[str]]) -> None:
        rows = [set() for _ in range(9)]
        cols = [set() for _ in range(9)]
        boxes = [set() for _ in range(9)]
        empty = []
        for r in range(9):
            for c in range(9):
                d = board[r][c]
                if d == ".":
                    empty.append((r, c))
                else:
                    rows[r].add(d)
                    cols[c].add(d)
                    boxes[r // 3 * 3 + c // 3].add(d)
        digits = set("123456789")

        def go():
            if not empty:
                return True
            best_i, best_opts = -1, None
            for i, (r, c) in enumerate(empty):
                opts = digits - rows[r] - cols[c] - boxes[r // 3 * 3 + c // 3]
                if best_opts is None or len(opts) < len(best_opts):
                    best_i, best_opts = i, opts
                    if len(opts) <= 1:
                        break
            r, c = empty[best_i]
            empty[best_i] = empty[-1]
            empty.pop()
            b = r // 3 * 3 + c // 3
            for d in sorted(best_opts):
                board[r][c] = d
                rows[r].add(d)
                cols[c].add(d)
                boxes[b].add(d)
                if go():
                    return True
                rows[r].discard(d)
                cols[c].discard(d)
                boxes[b].discard(d)
            board[r][c] = "."
            empty.append((r, c))
            empty[best_i], empty[-1] = empty[-1], empty[best_i]
            return False

        go()
```

## Interview choice
Approach 1 [Likely]; the plain reading-order version is acceptable if time is short.
