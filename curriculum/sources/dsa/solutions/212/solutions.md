# 212. Word Search II: solutions

[LeetCode 212](https://leetcode.com/problems/word-search-ii/) · Labels: [Certain] = follows from the code or a proof; [Likely] = strong inference.

Words may be returned in any order; the checker sorts them.

## Brute force
**Idea.** The single-word search, once per word.

**Complexity.** Time O(W · R·C · 3^L), space O(L) [Certain].

```python
class Solution:
    def findWords(self, board: List[List[str]], words: List[str]) -> List[str]:
        R, C = len(board), len(board[0])

        def exist(word):
            def dfs(r, c, i):
                if not (0 <= r < R and 0 <= c < C) or board[r][c] != word[i]:
                    return False
                if i == len(word) - 1:
                    return True
                ch, board[r][c] = board[r][c], "#"
                found = any(dfs(r + dr, c + dc, i + 1) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                board[r][c] = ch
                return found
            return any(dfs(r, c, 0) for r in range(R) for c in range(C))

        return [w for w in words if exist(w)]
```

## Approach 1: Trie-guided DFS with pruning
**Idea.** One DFS per cell walks the board and the trie together; found words are cleared and empty trie branches removed. Tries are taught on Day 26, grid backtracking on Day 20.

**Why it works.** Invariant: during the DFS, the trie node reached corresponds exactly to the string spelled by the current path of distinct cells. A word is recorded exactly when such a path spells it, and clearing it prevents duplicates. Removing a child whose subtree holds no remaining words only removes paths that could not record anything [Certain].

**Complexity.** Time O(R·C · 4 · 3^(L−1)) worst case, usually far less after pruning; space O(total word length) [Certain].

```python
class Solution:
    def findWords(self, board: List[List[str]], words: List[str]) -> List[str]:
        root = {}
        for w in words:
            node = root
            for ch in w:
                node = node.setdefault(ch, {})
            node["$"] = w
        R, C, out = len(board), len(board[0]), []

        def dfs(r, c, parent):
            ch = board[r][c]
            node = parent[ch]
            word = node.pop("$", None)
            if word:
                out.append(word)
            board[r][c] = "#"
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < R and 0 <= nc < C and board[nr][nc] in node:
                    dfs(nr, nc, node)
            board[r][c] = ch
            if not node:
                del parent[ch]

        for r in range(R):
            for c in range(C):
                if board[r][c] in root:
                    dfs(r, c, root)
        return out
```

## Interview choice
Approach 1 [Likely]; explain the three details that matter in practice: store the word at its end node, clear it once found, prune empty branches.
