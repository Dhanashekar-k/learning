# 211. Design Add and Search Words Data Structure: model 7-step loop

[LeetCode 211](https://leetcode.com/problems/design-add-and-search-words-data-structure/) · Day 26, core · Tools allowed: Days 1 to 26 (tries with DFS, Day 26).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Words up to 25 lowercase letters; search patterns may contain at most 2 dots (`.` matches any letter); up to 10^4 calls [Likely].
- Comparing a pattern with every stored word is O(N·L) per search; a trie explores at most 26^2 branches for the dots [Certain].

**Common wrong turn here:** compiling a regular expression per search and running it over every word.

## 2. Contract
- **Input:** calls `addWord(word)` and `search(pattern)` on `WordDictionary()`.
- **Output:** `search` is True if some added word has the same length and matches the pattern letter by letter, where `.` matches any letter [Certain].
- **Edge cases the output must handle:**
  - a pattern of only dots;
  - a pattern longer or shorter than every word;
  - searching an empty dictionary.

**Common wrong turn here:** letting `.` match an empty position (patterns and words must have the same length).

## 3. Brute force
Keep all words; for a search, check each word of equal length character by character. Time O(N·L) per search, space O(N·L) [Certain].

**Common wrong turn here:** forgetting the length check.

## 4. Target complexity
O(L) per add; O(26^d · L) per search with d dots (at most 2) [Certain].

**Common wrong turn here:** expanding every dot into 26 strings and looking each up in a set (O(26^d) set lookups, each O(L) — workable for d ≤ 2, but say it).

## 5. Redundancy
> The brute force compares the pattern with every word, though in a trie a fixed letter selects one child, so only the dots branch.

**Common wrong turn here:** "too many words" without letting fixed letters prune.

## 6. Tool and invariant
> Trie with an end marker; search is a DFS over pattern positions where a letter follows its one child and a dot tries every child; the pattern matches exactly when some branch reaches the end of the pattern on a marked node.

**Common wrong turn here:** returning True at the end of the pattern without checking the end marker.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `addWord`: standard trie insert with an end marker.
2. `dfs(node, i)`: at `i == len(p)` return the marker; for a letter, recurse into that child if present; for a dot, try all children.
3. `search(p) = dfs(root, 0)`.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["WordDictionary", "addWord", "addWord", "addWord", "search", "search", "search", "search"], args = [[], ["bad"], ["dad"], ["mad"], ["pad"], ["bad"], [".ad"], ["b.."]]` | `[None, None, None, None, False, True, True, True]` | the ordinary case |
| `ops = ["WordDictionary", "search"], args = [[], ["."]]` | `[None, False]` | empty dictionary |
| `ops = ["WordDictionary", "addWord", "search", "search"], args = [[], ["a"], ["."], [".."]]` | `[None, None, True, False]` | length must match |
| `ops = ["WordDictionary", "addWord", "addWord", "search", "search"], args = [[], ["ab"], ["cd"], [".d"], ["a."]]` | `[None, None, None, True, True]` | a dot in either position |
| `ops = ["WordDictionary", "addWord", "search"], args = [[], ["abc"], ["..."]]` | `[None, None, True]` | all dots |

**Common wrong turn here:** no test where a dot pattern is longer than every word.

## If you got stuck
- **At step 3:** a comprehension gap. Match `".ad"` against the three words by hand.
- **At step 5:** the real algorithmic difficulty. A trie lets letters choose one path; only dots branch.
- **At step 7:** an implementation problem. Check the end marker when the pattern runs out.
