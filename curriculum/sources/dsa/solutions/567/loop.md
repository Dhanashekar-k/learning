# 567. Permutation in String: model 7-step loop

[LeetCode 567](https://leetcode.com/problems/permutation-in-string/) · Day 7, coverage set · Tools allowed: Days 1 to 7 (fixed-size sliding window with counts).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Both strings have length between 1 and 10^4; lowercase letters only [Likely].
- Recounting every window of length m = |s1| is O(n·m) = 10^8: too slow in Python; O(26·n) fits [Certain].

**Common wrong turn here:** generating permutations of `s1`, which is m! strings.

## 2. Contract
- **Input:** strings `s1` and `s2`.
- **Output:** `True` if some contiguous substring of `s2` is a rearrangement of `s1` [Certain].
- **Edge cases the output must handle:**
  - `s1` longer than `s2`: `False`;
  - the match at the very start or very end of `s2`;
  - repeated letters in `s1` (counts, not sets);
  - equal strings.

**Common wrong turn here:** testing subsequences instead of contiguous substrings.

## 3. Brute force
For each window of length m in `s2`, compare its sorted letters (or its counts) with those of `s1`. Time O(n·m log m) or O(n·m), space O(m) [Certain].

**Common wrong turn here:** comparing sets of letters, which accepts `"aab"` inside `"abb"`.

## 4. Target complexity
O(n) (with a 26-letter factor) [Certain].

**Common wrong turn here:** shrinking-window thinking from Day 5; the window here has a fixed length, which is simpler.

## 5. Redundancy
> The brute force recounts all m letters of every window, though consecutive windows differ by one letter entering and one leaving.

**Common wrong turn here:** "sorting each window is slow"; counting each window is still O(m) per window.

## 6. Tool and invariant
> A window of exactly m letters with a 26-slot count array: after each slide the array equals the counts of the current window, and the window is a permutation of `s1` exactly when the array equals `s1`'s counts.

**Common wrong turn here:** comparing before the window has reached length m.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `len(s1) > len(s2)`, return `False`.
2. Count `s1` into `need`; count the first m letters of `s2` into `have`; if equal, return `True`.
3. For each next index i: add `s2[i]`, remove `s2[i − m]`; if `have == need`, return `True`.
4. Return `False`.

| Input | Expected | What it catches |
|---|---|---|
| `s1 = "ab", s2 = "eidbaooo"` | `True` | the ordinary case |
| `s1 = "ab", s2 = "eidboaoo"` | `False` | letters present but not adjacent |
| `s1 = "adc", s2 = "dcda"` | `True` | match at the end |
| `s1 = "abc", s2 = "ab"` | `False` | `s1` longer than `s2` |
| `s1 = "a", s2 = "a"` | `True` | equal one-letter strings |
| `s1 = "aab", s2 = "abab"` | `True` | repeated letters, counts must match |

**Common wrong turn here:** forgetting to test the first window before the slide loop.

## If you got stuck
- **At step 3:** a comprehension gap. "Permutation of s1 as a substring" means "a window of length |s1| with the same letter counts"; say that sentence first.
- **At step 5:** the real algorithmic difficulty here is small: the window length is fixed, so each step is one add and one remove.
- **At step 7:** an implementation problem. Check the first window, remove the letter at `i − m`, and handle `|s1| > |s2|`.
