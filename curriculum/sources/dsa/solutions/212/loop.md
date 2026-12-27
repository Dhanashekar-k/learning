# 212. Word Search II: model 7-step loop

[LeetCode 212](https://leetcode.com/problems/word-search-ii/) · Day 28, coverage set · Tools allowed: Days 1 to 28 (tries, Day 26; grid backtracking, Day 20).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Board up to 12 × 12; up to 3·10^4 distinct words of 1 to 10 lowercase letters [Likely].
- Running Word Search once per word costs 3·10^4 separate grid searches: too slow. One grid search guided by a trie of all words shares the work [Certain].

**Common wrong turn here:** looping over words and calling the single-word search for each.

## 2. Contract
- **Input:** `board` and `words`.
- **Output:** every word that can be traced on the board (adjacent cells, no cell reused within one word), any order, each once [Certain].
- **Edge cases the output must handle:**
  - a word found along several paths (report once);
  - words that are prefixes of other words;
  - a word that needs to reuse a cell (not found).

**Common wrong turn here:** reporting a word twice when it can be traced in two ways.

## 3. Brute force
For each word, run the single-word DFS from every cell. Time O(W · R·C · 3^L), space O(L) [Certain].

**Common wrong turn here:** not stopping a word's search after its first success.

## 4. Target complexity
O(R·C · 3^L) for the shared search, plus O(total word length) to build the trie [Certain].

**Common wrong turn here:** building a set of every board path up to length 10 (millions of strings).

## 5. Redundancy
> Searching word by word re-walks the same board paths for every word that shares a prefix, though a trie lets one DFS follow all words with that prefix at once and abandon a path as soon as no word continues it.

**Common wrong turn here:** "searches repeat" without merging the words into a trie.

## 6. Tool and invariant
> DFS from each cell walking the trie in step with the board: the current trie node always corresponds to the letters on the current path; when it marks a word, record it and unmark it; prune trie nodes that become empty so later searches stop earlier.

**Common wrong turn here:** forgetting to unmark found words, which duplicates them in the output.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build a trie; store the full word at its end node.
2. DFS(r, c, node): step into `node[board[r][c]]`, record and clear any word there, mark the cell, recurse to neighbours, restore the cell, remove the child if it became empty.
3. Run DFS from every cell; return the recorded words.

| Input | Expected | What it catches |
|---|---|---|
| `board = [["o", "a", "a", "n"], ["e", "t", "a", "e"], ["i", "h", "k", "r"], ["i", "f", "l", "v"]], words = ["oath", "pea", "eat", "rain"]` | `["eat", "oath"]` | the ordinary case |
| `board = [["a", "b"], ["c", "d"]], words = ["abcb"]` | `[]` | reuse is not allowed |
| `board = [["a"]], words = ["a", "b"]` | `["a"]` | one cell |
| `board = [["a", "a"]], words = ["aaa", "aa"]` | `["aa"]` | too long for the board |
| `board = [["a", "b"], ["c", "d"]], words = ["ab", "abdc", "cdba", "acdb", "x"]` | `["ab", "abdc", "acdb", "cdba"]` | several paths and prefixes |

**Common wrong turn here:** comparing order; the checker sorts.

## If you got stuck
- **At step 3:** a comprehension gap. Trace `"oath"` on the first board.
- **At step 5:** the real algorithmic difficulty. Put all words in a trie and walk it together with the board.
- **At step 7:** an implementation problem. Clear found words; restore cells; prune empty trie branches.
