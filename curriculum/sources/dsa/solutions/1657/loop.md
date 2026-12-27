# 1657. Determine if Two Strings Are Close: model 7-step loop

[LeetCode 1657](https://leetcode.com/problems/determine-if-two-strings-are-close/) · Day 3, core · Tools allowed: Days 1 to 3 (hash maps, counting, sorting small lists).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Both strings have length up to 10^5; lowercase letters only [Likely].
- Searching over sequences of operations is hopeless at this size; the answer must come from properties that the operations cannot change [Certain].
- 26 letters, so anything per letter is O(26) [Certain].

**Common wrong turn here:** trying to simulate operations at all; the constraints say "find what is invariant".

## 2. Contract
- **Input:** strings `word1` and `word2`.
- **Output:** `True` if `word2` can be reached from `word1` using any number of: (1) swapping two positions; (2) exchanging two letters that both occur, turning every copy of one into the other and vice versa [Certain].
- **Edge cases the output must handle:**
  - different lengths: never close;
  - same counts in some order but a letter set that differs (`"uau"` and `"ssx"`);
  - same letter set but counts that differ as a multiset;
  - identical strings.

**Common wrong turn here:** allowing operation 2 to turn a letter into one that does not occur in the word; both letters must already be present.

## 3. Brute force
Breadth-first search over strings reachable from `word1` by the two operations, stopping if `word2` appears. Exponential in the length; usable only on tiny inputs, as a way to discover the invariant [Certain].

**Common wrong turn here:** declaring "no brute force exists"; an exhaustive search always exists and is how you test a conjectured invariant on small cases.

## 4. Target complexity
O(n + m) [Certain].

**Common wrong turn here:** sorting the strings themselves (O(n log n)), which captures operation 1 but not operation 2.

## 5. Redundancy
> The brute force explores whole strings, though operation 1 makes positions irrelevant and operation 2 makes letter names interchangeable, so only the set of letters and the multiset of counts can matter.

**Common wrong turn here:** naming only operation 1 (positions) and then comparing letter counts directly, which rejects pairs that operation 2 can fix.

## 6. Tool and invariant
> Count the letters of each word: they are close exactly when both use the same set of letters and their counts, sorted, are the same list; both properties survive every operation, and together they are enough to reach one word from the other.

**Common wrong turn here:** checking the sorted counts but not the letter sets, which accepts `"uau"` and `"ssx"`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If the lengths differ, return `False`.
2. Count letters of both words.
3. Return whether the key sets are equal and the sorted count lists are equal.

| Input | Expected | What it catches |
|---|---|---|
| `word1 = "abc", word2 = "bca"` | `True` | operation 1 only |
| `word1 = "a", word2 = "aa"` | `False` | different lengths |
| `word1 = "cabbba", word2 = "abbccc"` | `True` | operation 2 needed |
| `word1 = "uau", word2 = "ssx"` | `False` | counts match, letter sets differ |
| `word1 = "aab", word2 = "abb"` | `True` | swapping the names a and b |
| `word1 = "aabbcc", word2 = "aaabbc"` | `False` | same letter set, different count multiset |

**Common wrong turn here:** testing only pairs from the examples, which never separate the two conditions; include one case that fails each condition alone.

## If you got stuck
- **At step 3:** a comprehension gap. Apply each operation once to `"aab"` by hand and list what you can reach.
- **At step 5:** the real algorithmic difficulty. Ask "what can the operations never change?" Positions are free, names are free, so what remains is which letters exist and how big the groups are.
- **At step 7:** an implementation problem. Two separate comparisons are needed; testing one of them only is the usual bug.
