# 208. Implement Trie (Prefix Tree): model 7-step loop

[LeetCode 208](https://leetcode.com/problems/implement-trie-prefix-tree/) · Day 26, core · Tools allowed: Days 1 to 26 (tries, Day 26).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Words and prefixes of 1 to 2000 lowercase letters; up to 3·10^4 calls in total [Likely].
- Scanning all stored words for each `startsWith` is O(N·L) per call, up to about 3·10^4 · 3·10^4 · L: too slow. O(L) per call is the target [Certain].

**Common wrong turn here:** storing only a set of words, which answers `search` but not `startsWith`.

## 2. Contract
- **Input:** calls `insert(word)`, `search(word)`, `startsWith(prefix)` on `Trie()`.
- **Output:** `search` is True if the exact word was inserted; `startsWith` is True if some inserted word begins with the prefix [Certain].
- **Edge cases the output must handle:**
  - a prefix that is itself a word only after it is inserted;
  - a word longer than any inserted word;
  - inserting the same word twice.

**Common wrong turn here:** `search("app")` returning True because `"apple"` was inserted.

## 3. Brute force
Keep a list of words; `search` checks membership, `startsWith` checks every word with `str.startswith`. Time O(1) insert, O(N·L) per query, space O(N·L) [Certain].

**Common wrong turn here:** forgetting that `search` must match whole words.

## 4. Target complexity
O(L) per operation [Certain].

**Common wrong turn here:** hashing every prefix of every word (O(L^2) per insert, heavy memory).

## 5. Redundancy
> The brute force compares the query against every stored word, though words sharing a prefix share that prefix's characters, so a tree of characters walks the query once.

**Common wrong turn here:** "too many comparisons" without sharing prefixes.

## 6. Tool and invariant
> A trie: each node maps a character to a child, and a node is marked as the end of a word when an inserted word ends there; a string is a prefix of some word exactly when walking it never falls off the trie, and a word exactly when it also ends on a marked node.

**Common wrong turn here:** marking the end on the parent of the last character's node.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `insert`: walk from the root creating missing children; mark the last node.
2. `walk(s)`: follow children; return the final node or None.
3. `search`: walked node exists and is marked; `startsWith`: walked node exists.

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["Trie", "insert", "search", "search", "startsWith", "insert", "search"], args = [[], ["apple"], ["apple"], ["app"], ["app"], ["app"], ["app"]]` | `[None, None, True, False, True, None, True]` | prefix versus word |
| `ops = ["Trie", "search"], args = [[], ["a"]]` | `[None, False]` | empty trie |
| `ops = ["Trie", "insert", "insert", "search", "search", "startsWith"], args = [[], ["a"], ["ab"], ["a"], ["b"], ["ab"]]` | `[None, None, None, True, False, True]` | one-letter words |
| `ops = ["Trie", "insert", "search", "startsWith"], args = [[], ["hello"], ["hell"], ["helloo"]]` | `[None, None, False, False]` | queries past the stored word |
| `ops = ["Trie", "insert", "insert", "search"], args = [[], ["x"], ["x"], ["x"]]` | `[None, None, None, True]` | duplicate insert |

**Common wrong turn here:** no query longer than every stored word.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the trie for `"apple"` and `"app"`.
- **At step 5:** the real algorithmic difficulty here is small: share prefixes in a tree.
- **At step 7:** an implementation problem. A separate end-of-word flag on the node where the word ends.
