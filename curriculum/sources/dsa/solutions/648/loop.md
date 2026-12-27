# 648. Replace Words: model 7-step loop

[LeetCode 648](https://leetcode.com/problems/replace-words/) · Test 4, cold · Best tool: a trie of roots, walked once per word (Day 26).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 1000 roots of length 1 to 100; the sentence has up to 10^6 characters of lowercase words separated by single spaces [Likely].
- Checking every root against every word is O(words · roots · L): up to 10^5 words × 1000 roots is too slow. Each word should cost O(min(len, 100)) [Certain].

**Common wrong turn here:** `word.startswith(root)` for every root and every word.

## 2. Contract
- **Input:** `dictionary` (roots) and `sentence`.
- **Output:** the sentence with every word replaced by the shortest root that is a prefix of it; words with no such root stay unchanged [Certain].
- **Edge cases the output must handle:**
  - several roots are prefixes (pick the shortest);
  - a root longer than the word (not a prefix);
  - no word matches.

**Common wrong turn here:** picking the first matching root in dictionary order instead of the shortest.

## 3. Brute force
For each word, test every root with `startswith` and keep the shortest match. Time O(words · D · L), space O(output) [Certain].

**Common wrong turn here:** sorting roots by length and stopping at the first match is correct, but still O(words · D) checks.

## 4. Target complexity
O(total characters) with a trie [Certain].

**Common wrong turn here:** a regular expression built from all roots, whose cost is hard to bound.

## 5. Redundancy
> Testing every root separately re-reads the same leading letters of the word for each root, though walking the word's letters down a trie of roots meets the shortest matching root first and stops there.

**Common wrong turn here:** "root checks repeat" without the trie (or a set of prefixes by length).

## 6. Tool and invariant
> Walk each word's letters down the trie; the node reached after i letters represents the word's first i letters, so the first node marked as a root end gives the shortest root, and falling off the trie means no root matches.

**Common wrong turn here:** continuing past the first root end, which finds a longer root.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build a trie; mark root ends.
2. For each word, walk letters until a root end (replace) or a missing child (keep the word).
3. Join with spaces.

| Input | Expected | What it catches |
|---|---|---|
| `dictionary = ["cat", "bat", "rat"], sentence = "the cattle was rattled by the battery"` | `"the cat was rat by the bat"` | the ordinary case |
| `dictionary = ["a", "b", "c"], sentence = "aadsfasf absbs bbab cadsfafs"` | `"a a b c"` | one-letter roots |
| `dictionary = ["a", "aa", "aaa"], sentence = "aaaa aaa aa a"` | `"a a a a"` | shortest root wins |
| `dictionary = ["abc"], sentence = "ab abc abcd"` | `"ab abc abc"` | root longer than the word |
| `dictionary = ["xyz"], sentence = "abc def"` | `"abc def"` | nothing matches |

**Common wrong turn here:** no test where a longer root is listed before a shorter one.

## If you got stuck
- **At step 3:** a comprehension gap. In the third test, list every root that is a prefix of "aaaa".
- **At step 5:** the real algorithmic difficulty here is small: put the roots in a trie and stop at the first root end.
- **At step 7:** an implementation problem. Stop at the first root end; keep the word if the walk falls off.
