# 5. Longest Palindromic Substring: model 7-step loop

[LeetCode 5](https://leetcode.com/problems/longest-palindromic-substring/) · Day 30 · Tools allowed: Days 1 to 30 (two pointers, Day 4; palindrome DP, Day 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 1000; digits and English letters [Likely].
- O(n^3) is 10^9: too slow. O(n^2) center expansion is 10^6 steps at most [Certain].

**Common wrong turn here:** reversing s and taking the longest common substring, which can match a non-palindrome (for example "abacdfgdcaba").

## 2. Contract
- **Input:** `s`.
- **Output:** a longest palindromic substring; any one of them if several tie [Certain].
- **Edge cases the output must handle:**
  - even-length palindromes;
  - a single character;
  - the whole string.

**Common wrong turn here:** expanding only around single characters, which misses "bb".

## 3. Brute force
Check every substring for being a palindrome. Time O(n^3), space O(1) [Certain].

**Common wrong turn here:** building reversed copies for every substring, which also costs O(n) memory each time.

## 4. Target complexity
O(n^2) time, O(1) space; O(n) with Manacher's algorithm [Certain].

**Common wrong turn here:** a full O(n^2) boolean table when O(1) extra space works.

## 5. Redundancy
> Checking each substring separately repeats the comparisons of its inner substring, though every palindrome grows outward from a center, so expanding from each of the 2n − 1 centers checks each palindrome's characters once per center.

**Common wrong turn here:** "substring checks repeat" without the center idea.

## 6. Tool and invariant
> For each center (a character, or the gap between two characters), expand while the two ends match; when expansion stops, the last matching window is the longest palindrome with that center.

**Common wrong turn here:** off-by-one when converting the stopped pointers back to the window.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For each i, expand around (i, i) and (i, i + 1).
2. Track the longest window found.
3. Return that substring.

| Input | Expected | What it catches |
|---|---|---|
| `s = "babad"` | `"bab"` | ties ("aba" is also accepted) |
| `s = "cbbd"` | `"bb"` | even center |
| `s = "a"` | `"a"` | one character |
| `s = "ac"` | `"a"` | no palindrome longer than 1 ("c" also accepted) |
| `s = "aaaa"` | `"aaaa"` | the whole string |
| `s = "forgeeksskeegfor"` | `"geeksskeeg"` | long even palindrome |

**Common wrong turn here:** comparing to one specific answer when ties are allowed; the checker accepts any longest palindrome.

## If you got stuck
- **At step 3:** a comprehension gap. List every palindrome in "cbbd".
- **At step 5:** the real algorithmic difficulty here is small: grow palindromes from their centers.
- **At step 7:** an implementation problem. Two expansions per index; slice `s[l + 1 : r]` after the loop.
