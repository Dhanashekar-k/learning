# Trie Implementation and Advanced Operations: model 7-step loop

[Trie Implementation and Advanced Operations (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/trie-implementation-and-advanced-operations?category=triessubc&source=strivers-a2z-dsa-sheet) · Day 26, optional · Tools allowed: Days 1 to 26 (tries, Day 26)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Interface used here (LeetCode 1804's): class `Trie` with `insert(word)`, `countWordsEqualTo(word)`, `countWordsStartingWith(prefix)` and `erase(word)`, where erase is only called for a word currently present [Unclear].

## 1. Constraints
- Up to 3 · 10^4 calls, words up to 2000 lowercase letters [Unclear].
- A trie with pass and end counts makes every call O(L) [Certain].

**Common wrong turn here:** removing trie nodes on erase (counts are enough).

## 2. Contract
- **Input:** a sequence of operations.
- **Output:** the two counts for each query [Certain].
- **Edge cases the output must handle:**
  - the same word inserted twice;
  - erase then query;
  - a prefix that is also a full word.

**Common wrong turn here:** counting distinct words instead of copies.

## 3. Brute force
A Counter of words; prefix count scans every distinct word. Time O(W · L) per prefix query, O(L) otherwise, space O(total length) [Certain].

**Common wrong turn here:** erasing all copies at once.

## 4. Target complexity
O(L) per call [Certain].

**Common wrong turn here:** nothing faster: the word must be read.

## 5. Redundancy
> The prefix scan checks every stored word, though in a trie all words with a given prefix pass through one node, so a counter on that node answers the query.

**Common wrong turn here:** not naming the pass counter.

## 6. Tool and invariant
> node.pas = number of stored words (with multiplicity) whose path passes through node; node.end = number ending there; insert adds 1 along the path, erase subtracts 1.

**Common wrong turn here:** forgetting to update the root's pass count when the empty prefix can be queried.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Node with kids, pas, end.
2. insert and erase walk the word, adjusting pas, then end.
3. Queries walk and read end or pas (0 if the walk falls off).

| Input | Expected | What it catches |
|---|---|---|
| `ops = ["Trie", "insert", "insert", "countWordsEqualTo", "countWordsStartingWith", "erase", "countWordsEqualTo", "countWordsStartingWith", "erase", "countWordsStartingWith"], args = [[], ["apple"], ["apple"], ["apple"], ["app"], ["apple"], ["apple"], ["app"], ["apple"], ["app"]]` | `[None, None, None, 2, 2, None, 1, 1, None, 0]` | duplicates and erase |
| `ops = ["Trie", "countWordsEqualTo", "countWordsStartingWith"], args = [[], ["a"], ["a"]]` | `[None, 0, 0]` | empty trie |
| `ops = ["Trie", "insert", "insert", "countWordsEqualTo", "countWordsStartingWith"], args = [[], ["app"], ["apple"], ["app"], ["app"]]` | `[None, None, None, 1, 2]` | prefix is a word |
| `ops = ["Trie", "insert", "countWordsStartingWith", "countWordsEqualTo"], args = [[], ["abc"], ["abcd"], ["ab"]]` | `[None, None, 0, 0]` | query longer than any word |

**Common wrong turn here:** no erase test.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the trie after the two inserts in the first test.
- **At step 5:** the real algorithmic difficulty. Which node do all words with a prefix share?
- **At step 7:** an implementation problem. Keep a pass count on every node.
