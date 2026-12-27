# 290. Word Pattern: model 7-step loop

[LeetCode 290](https://leetcode.com/problems/word-pattern/) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(pattern) ≤ 300; s has up to 3000 characters, words separated by single spaces [Likely].
- Two maps are O(len(s)) [Certain].

**Common wrong turn here:** ignoring a length mismatch between letters and words.

## 2. Contract
- **Input:** `pattern` (letters) and `s` (space-separated words).
- **Output:** `True` if a bijection maps letters to words so that pattern becomes s [Certain].
- **Edge cases the output must handle:**
  - different counts of letters and words (False);
  - two letters to one word (False);
  - one letter to two words (False).

**Common wrong turn here:** allowing two letters to share a word.

## 3. Brute force
For every pair of positions, require equal letters exactly when the words are equal. Time O(k^2 · L) for k words of length L, space O(k) [Certain].

**Common wrong turn here:** comparing characters of s instead of words.

## 4. Target complexity
O(len(s)) [Certain].

**Common wrong turn here:** sorting words, which loses positions.

## 5. Redundancy
> The pair test compares every pair of positions, though a bijection is captured by a letter→word map and a word→letter map built in one pass.

**Common wrong turn here:** keeping only one direction.

## 6. Tool and invariant
> After each position, the two maps are inverse partial maps consistent with every earlier (letter, word) pair; a contradiction returns False.

**Common wrong turn here:** splitting s on single characters instead of spaces.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. words = s.split(); fail if the counts differ.
2. Check and record both maps per position.
3. Return True.

| Input | Expected | What it catches |
|---|---|---|
| `pattern = "abba", s = "dog cat cat dog"` | `True` | the ordinary case |
| `pattern = "abba", s = "dog cat cat fish"` | `False` | one letter to two words |
| `pattern = "aaaa", s = "dog cat cat dog"` | `False` | one letter to several words |
| `pattern = "abba", s = "dog dog dog dog"` | `False` | two letters to one word |
| `pattern = "aaa", s = "dog dog"` | `False` | count mismatch |

**Common wrong turn here:** no count-mismatch test.

## If you got stuck
- **At step 3:** a comprehension gap. Map the letters of 'abba' to the words by hand.
- **At step 5:** the real algorithmic difficulty. Why do you need both directions?
- **At step 7:** an implementation problem. Compare counts first.
