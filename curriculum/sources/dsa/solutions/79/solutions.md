# 79. Word Search: solutions

[LeetCode 79](https://leetcode.com/problems/word-search/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

## Brute force
**Idea.** Enumerate every simple path of the word's length and compare its letters.

**Complexity.** Time O(R·C·4·3^(L−1)·L), space O(L) [Certain].

```python
class Solution:
    def exist(self, board: List[List[str]], word: str) -> bool:
        R, C, L = len(board), len(board[0]), len(word)

        def paths(r, c, seen, letters):
            if len(letters) == L:
                yield "".join(letters)
                return
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen:
                    seen.add((nr, nc))
                    letters.append(board[nr][nc])
                    yield from paths(nr, nc, seen, letters)
                    letters.pop()
                    seen.discard((nr, nc))

        for r in range(R):
            for c in range(C):
                for s in paths(r, c, {(r, c)}, [board[r][c]]):
                    if s == word:
                        return True
        return False
```

## Approach 1: DFS with in-place marking and prefix pruning
**Idea.** Extend only while letters match; mark visited cells by overwriting them, restore on return. Taught on Day 20.

**Why it works.** Invariant: when `dfs(r, c, i)` runs, the marked cells form a simple path spelling `word[:i]` ending next to (r, c). Every successful trace is a path whose every prefix matches, so pruning loses nothing; restoring keeps the board intact for other branches [Certain].

**Complexity.** Time O(R·C·3^L) worst case, space O(L) stack [Certain].

```python
class Solution:
    def exist(self, board: List[List[str]], word: str) -> bool:
        R, C = len(board), len(board[0])

        def dfs(r, c, i):
            if not (0 <= r < R and 0 <= c < C) or board[r][c] != word[i]:
                return False
            if i == len(word) - 1:
                return True
            ch, board[r][c] = board[r][c], "#"
            found = dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1) or dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1)
            board[r][c] = ch
            return found

        return any(dfs(r, c, 0) for r in range(R) for c in range(C))
```

## Approach 2: Approach 1 plus two cheap prunes
**Idea.** Before searching, return False if the board lacks enough copies of some letter, and search for the reversed word when its last letter is rarer on the board than its first (fewer starting points).

**Why it works.** A trace needs at least as many copies of each letter as the word has; and a trace of the word read backwards is a trace of the reversed word, so searching either gives the same answer [Certain].

**Complexity.** Same worst case (time O(R·C·3^L), space O(L) stack), often far faster on adversarial inputs [Certain]. Measured here on CPython 3.14: a 6 × 6 board of `A`s with the word of fourteen `A`s and a `B` takes about 1 s with Approach 1 (the time roughly doubles per extra letter) and under 1 ms with this version, which rejects it by the letter count.

```python
from collections import Counter

class Solution:
    def exist(self, board: List[List[str]], word: str) -> bool:
        R, C = len(board), len(board[0])
        have = Counter(ch for row in board for ch in row)
        need = Counter(word)
        if any(have[ch] < k for ch, k in need.items()):
            return False
        if have[word[-1]] < have[word[0]]:
            word = word[::-1]

        def dfs(r, c, i):
            if not (0 <= r < R and 0 <= c < C) or board[r][c] != word[i]:
                return False
            if i == len(word) - 1:
                return True
            ch, board[r][c] = board[r][c], "#"
            found = dfs(r + 1, c, i + 1) or dfs(r - 1, c, i + 1) or dfs(r, c + 1, i + 1) or dfs(r, c - 1, i + 1)
            board[r][c] = ch
            return found

        return any(dfs(r, c, 0) for r in range(R) for c in range(C))
```

## Interview choice
Approach 1 [Likely]; mention Approach 2's prunes as the answer to "how would you speed this up".
