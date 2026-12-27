# 763. Partition Labels: model 7-step loop

[LeetCode 763](https://leetcode.com/problems/partition-labels/) · Day 32 · Tools allowed: Days 1 to 32 (greedy, Day 32; intervals, Day 13).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 500, lowercase letters [Likely].
- One pass after recording each letter's last index: O(n) [Certain].

**Common wrong turn here:** cutting as soon as the current letter does not appear later, ignoring letters seen earlier in the part.

## 2. Contract
- **Input:** `s`.
- **Output:** the sizes of the parts, in order, of a split into as many parts as possible such that each letter appears in at most one part [Certain].
- **Edge cases the output must handle:**
  - one part (some letter spans everything);
  - all distinct letters (all parts of size 1);
  - one character.

**Common wrong turn here:** returning the parts themselves instead of their sizes.

## 3. Brute force
A cut after index i is valid exactly when no letter appears on both sides, and validity of one cut does not depend on the others; so test every cut position by comparing the letter sets of `s[:i + 1]` and `s[i + 1:]`, and cut at every valid one. Time O(n^2), space O(n) [Certain]. (Trying every set of cuts, O(2^n), is the fully naive version.)

**Common wrong turn here:** thinking cuts interact; a cut's validity depends only on the two sides of the whole string.

## 4. Target complexity
O(n) time, O(26) space [Certain].

**Common wrong turn here:** sorting letter intervals when the string order already gives them.

## 5. Redundancy
> Comparing letter sets for each cut rescans the string every time, though a cut after i is allowed exactly when every letter seen so far ends by i, so one scan tracking the farthest last occurrence decides every cut.

**Common wrong turn here:** "cut checks repeat" without the "farthest last occurrence" rule.

## 6. Tool and invariant
> Scan with `end` = the largest last-occurrence index of letters in the current part; when i == end, the part can be closed (and must be, to maximise the count).

**Common wrong turn here:** closing the part at the current letter's last index instead of the running maximum.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `last[c]` for each letter.
2. Scan: `end = max(end, last[s[i]])`; if i == end, record `i − start + 1` and set `start = i + 1`.
3. Return the sizes.

| Input | Expected | What it catches |
|---|---|---|
| `s = "ababcbacadefegdehijhklij"` | `[9, 7, 8]` | the ordinary case |
| `s = "eccbbbbdec"` | `[10]` | one part |
| `s = "a"` | `[1]` | one character |
| `s = "abc"` | `[1, 1, 1]` | all distinct |
| `s = "caedbdedda"` | `[1, 9]` | an early letter extends the part |

**Common wrong turn here:** no test where a later letter in the part extends `end`.

## If you got stuck
- **At step 3:** a comprehension gap. Why can't "ababcbaca" be split further?
- **At step 5:** the real algorithmic difficulty here is small: a cut is allowed when every letter so far has ended.
- **At step 7:** an implementation problem. Update end before comparing with i.
