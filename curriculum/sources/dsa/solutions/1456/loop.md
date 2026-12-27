# 1456. Maximum Number of Vowels in a Substring of Given Length: model 7-step loop

[LeetCode 1456](https://leetcode.com/problems/maximum-number-of-vowels-in-a-substring-of-given-length/) · Day 10, mixed (unlabelled practice) · Best tool: a fixed-size sliding window, taught on Day 5.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Length up to 10^5; lowercase letters; 1 ≤ k ≤ n [Likely].
- Recounting each window is O(n·k), up to 2.5·10^9: too slow; O(n) fits [Certain].

**Common wrong turn here:** forgetting that k is fixed, and building a variable-size window.

## 2. Contract
- **Input:** a string `s` and an integer `k`.
- **Output:** the largest number of vowels (`a e i o u`) in any substring of length exactly k [Certain].
- **Edge cases the output must handle:**
  - no vowels at all: 0;
  - k = n;
  - k = 1;
  - the best window at the very end.

**Common wrong turn here:** counting `y` as a vowel.

## 3. Brute force
Count vowels in every window of length k. Time O(n·k), space O(1) [Certain].

**Common wrong turn here:** slicing each window and calling it O(n).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** prefix counts are fine (O(n) with O(n) memory) but more than needed.

## 5. Redundancy
> The brute force recounts the k − 1 characters that consecutive windows share.

**Common wrong turn here:** "vowel checks are slow"; a set lookup is O(1).

## 6. Tool and invariant
> A window of exactly k characters with its vowel count: sliding right adds one if the entering character is a vowel and subtracts one if the leaving character is a vowel, so the count always matches the current window.

**Common wrong turn here:** subtracting for `s[i − k + 1]` (still inside) instead of `s[i − k]`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Count vowels in `s[:k]`; `best = count`.
2. For i from k to n − 1: add `s[i] in vowels`, subtract `s[i − k] in vowels`; update `best`.
3. Return `best` (you may stop early when `best == k`).

| Input | Expected | What it catches |
|---|---|---|
| `s = "abciiidef", k = 3` | `3` | the ordinary case |
| `s = "aeiou", k = 2` | `2` | all vowels |
| `s = "leetcode", k = 3` | `2` | the best window in the middle |
| `s = "rhythms", k = 4` | `0` | no vowels (and no `y`) |
| `s = "tryhard", k = 4` | `1` | one vowel at the end |
| `s = "a", k = 1` | `1` | n = k = 1 |

**Common wrong turn here:** testing only k = 3.

## If you got stuck
- **At step 3:** a comprehension gap. Write the vowel count of each window in the first example.
- **At step 5:** the real algorithmic difficulty here is small: one character in, one out.
- **At step 7:** an implementation problem. The leaving index is `i − k`.
