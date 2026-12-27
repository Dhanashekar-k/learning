# Longest Word with All Prefixes: model 7-step loop

[Longest Valid Word with All Prefixes (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/longest-valid-word-with-all-prefixes/1) · Day 26, optional · Tools allowed: Days 1 to 26 (tries, Day 26)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Definition used here: return the longest word all of whose proper prefixes are also in the list, breaking ties by the lexicographically smallest, or "" if no word qualifies (a one-letter word always qualifies); signature `longestValidWord(self, words)` [Unclear].

## 1. Constraints
- Up to 10^5 words, total length up to 10^5 [Unclear].
- A trie walk or a sort by length is near-linear [Certain].

**Common wrong turn here:** checking only the one-shorter prefix without making sure it was itself valid.

## 2. Contract
- **Input:** `words`.
- **Output:** the chosen word, or "" [Certain].
- **Edge cases the output must handle:**
  - ties in length (smallest wins);
  - a long word missing one middle prefix;
  - duplicates.

**Common wrong turn here:** returning the longest word regardless of prefixes.

## 3. Brute force
For each word, check every proper prefix by membership in the list. Time O(n · L · n · L) with list membership, space O(1) [Certain].

**Common wrong turn here:** including the word itself in the prefix check (harmless) or excluding one-letter words (wrong).

## 4. Target complexity
O(total length · log n) with sorting, or O(total length) with a trie [Certain].

**Common wrong turn here:** nothing much faster: every character is read.

## 5. Redundancy
> Each word rechecks prefixes that are shared with other words, though a word is valid exactly when its one-shorter prefix is valid, so processing words by length needs one lookup per word.

**Common wrong turn here:** not naming the one-shorter-prefix recurrence.

## 6. Tool and invariant
> Processing words in (length, text) order, good holds every valid word seen so far; w is valid iff w[:−1] ∈ good, and the first valid word of a new maximum length is the smallest of that length.

**Common wrong turn here:** sorting by text only.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Sort distinct words by (length, text); good = {""}.
2. Add w to good when w[:−1] is in good; update best when strictly longer.
3. Return best.

| Input | Expected | What it catches |
|---|---|---|
| `words = ["w", "wo", "wor", "worl", "world"]` | `"world"` | the ordinary case |
| `words = ["a", "banana", "app", "appl", "ap", "apply", "apple"]` | `"apple"` | tie by length |
| `words = ["abc", "bc"]` | `""` | no valid word |
| `words = ["b", "a"]` | `"a"` | one-letter tie |

**Common wrong turn here:** no tie test.

## If you got stuck
- **At step 3:** a comprehension gap. Check the prefixes of 'apply' and 'apple' by hand.
- **At step 5:** the real algorithmic difficulty. How does a word's validity depend on a shorter word?
- **At step 7:** an implementation problem. Sort by length, then text.
