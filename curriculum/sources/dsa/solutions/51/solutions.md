# 51. N-Queens: solutions

[LeetCode 51](https://leetcode.com/problems/n-queens/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Boards may be returned in any order; the checker sorts them.

## Brute force
**Idea.** Every permutation of columns, filtered for diagonal clashes.

**Complexity.** Time O(n^2·n!) as written (pairwise diagonal check), space O(n) [Certain].

```python
from itertools import permutations

class Solution:
    def solveNQueens(self, n: int) -> List[List[str]]:
        out = []
        for perm in permutations(range(n)):
            if all(abs(perm[i] - perm[j]) != j - i for i in range(n) for j in range(i + 1, n)):
                out.append(["." * c + "Q" + "." * (n - c - 1) for c in perm])
        return out
```

## Approach 1: Row-by-row backtracking with three sets
**Idea.** One queen per row; a column is safe if its column, diagonal and anti-diagonal are unused. Taught on Days 19 and 20.

**Why it works.** Two queens attack each other exactly when they share a row, a column, an `r − c` value or an `r + c` value. Rows are distinct by construction, and the sets forbid the other three, so every complete placement is valid; every valid placement is reached because no safe choice is skipped [Certain].

**Complexity.** Time exponential but pruned (at most O(n!) leaves, each rendered in O(n^2)), space O(n) besides the output [Certain].

```python
class Solution:
    def solveNQueens(self, n: int) -> List[List[str]]:
        out, queens = [], []
        cols, diag, anti = set(), set(), set()

        def go(r):
            if r == n:
                out.append(["." * c + "Q" + "." * (n - c - 1) for c in queens])
                return
            for c in range(n):
                if c in cols or r - c in diag or r + c in anti:
                    continue
                cols.add(c); diag.add(r - c); anti.add(r + c); queens.append(c)
                go(r + 1)
                cols.remove(c); diag.remove(r - c); anti.remove(r + c); queens.pop()

        go(0)
        return out
```

## Approach 2: Bitmask backtracking
**Idea.** Represent attacked columns and diagonals for the current row as bit masks; shift the diagonal masks by one as you go down a row, and iterate only over free bits. Bit tricks are taught on Day 36.

**Why it works.** For the next row, a queen at column c attacks column c, column c − 1 via one diagonal and c + 1 via the other; shifting the masks left and right by one moves those attacks down a row. `free & −free` extracts the lowest free column [Certain].

**Complexity.** Time: the same search tree as Approach 1 with O(1) steps; space O(n) [Certain].

```python
class Solution:
    def solveNQueens(self, n: int) -> List[List[str]]:
        full, out, queens = (1 << n) - 1, [], []

        def go(cols, left, right):
            if cols == full:
                out.append(["." * c + "Q" + "." * (n - c - 1) for c in queens])
                return
            free = full & ~(cols | left | right)
            while free:
                bit = free & -free
                free ^= bit
                queens.append(bit.bit_length() - 1)
                go(cols | bit, ((left | bit) << 1) & full, (right | bit) >> 1)
                queens.pop()

        go(0, 0, 0)
        return out
```

## Interview choice
Approach 1 [Likely]; name the `r − c` and `r + c` invariants. Approach 2 is the follow-up for speed.
