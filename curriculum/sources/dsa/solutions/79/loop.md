# 79. Word Search: model 7-step loop

[LeetCode 79](https://leetcode.com/problems/word-search/) · Day 20, core · Tools allowed: Days 1 to 20 (grid backtracking, Day 20).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Board up to 6 × 6 letters; word length 1 to 15; letters upper and lower case [Likely].
- The search is exponential in the word length (up to about 36 · 3^14 paths), so pruning on the first mismatching letter is what makes it fast in practice [Certain].

**Common wrong turn here:** BFS, which cannot track per-path visited cells cheaply.

## 2. Contract
- **Input:** `board` and `word`.
- **Output:** `True` if the word can be traced through horizontally or vertically adjacent cells without reusing a cell [Certain].
- **Edge cases the output must handle:**
  - a path that needs to reuse a cell (invalid);
  - a one-cell board;
  - the word longer than the number of cells.

**Common wrong turn here:** allowing diagonal moves.

## 3. Brute force
From every cell, enumerate every simple path with as many cells as the word has letters, and compare the letters along it with the word. Time O(R·C·4·3^(L−1)·L), space O(L) [Certain].

**Common wrong turn here:** comparing only after the full path is built, without noticing that most paths fail at the first letter.

## 4. Target complexity
Still exponential in the worst case, but pruned on the first mismatch: O(R·C·3^L) worst case [Certain].

**Common wrong turn here:** expecting polynomial time.

## 5. Redundancy
> The brute force extends paths whose letters already disagree with the word, though a path can only succeed if every prefix matches, so the search can stop at the first mismatching letter.

**Common wrong turn here:** "too many paths" without prefix pruning.

## 6. Tool and invariant
> DFS from each cell with index i: the current path spells `word[:i]` using distinct cells; at a cell, fail unless it matches `word[i]`, mark it used (for example overwrite it with `#`), try the four neighbours with i + 1, then restore the letter.

**Common wrong turn here:** not restoring the cell after the recursive calls, so later searches see a damaged board.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `dfs(r, c, i)`: if out of bounds or `board[r][c] != word[i]` return False; if `i == len(word) − 1` return True.
2. Mark the cell, try the four neighbours with `i + 1`, restore the cell.
3. Return True if any start cell succeeds.

| Input | Expected | What it catches |
|---|---|---|
| `board = [["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], word = "ABCCED"` | `True` | the ordinary case |
| `board = [["A", "B", "C", "E"], ["S", "F", "C", "S"], ["A", "D", "E", "E"]], word = "ABCB"` | `False` | a cell cannot be reused |
| `board = [["a"]], word = "a"` | `True` | one cell |
| `board = [["a", "b"], ["c", "d"]], word = "abdc"` | `True` | a turn around the square |
| `board = [["a", "a"]], word = "aaa"` | `False` | longer than the board |

**Common wrong turn here:** no test that tempts reuse.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the first word on the board with a pencil.
- **At step 5:** the real algorithmic difficulty here is small: stop as soon as a letter disagrees.
- **At step 7:** an implementation problem. Mark before recursing and restore after.
