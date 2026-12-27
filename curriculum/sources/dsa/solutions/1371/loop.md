# 1371. Find the Longest Substring Containing Vowels in Even Counts: model 7-step loop

[LeetCode 1371](https://leetcode.com/problems/find-the-longest-substring-containing-vowels-in-even-counts/) · Test 6, cold · Best tool: prefix parity bitmask with first-occurrence indices (Days 6 and 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 5·10^5, lowercase [Likely].
- O(n^2) substrings is far too many; a prefix-mask scan is O(n) [Certain].

**Common wrong turn here:** a sliding window, which has no monotone shrink condition for parity.

## 2. Contract
- **Input:** `s`.
- **Output:** the length of the longest substring in which each of a, e, i, o, u appears an even number of times (zero counts as even) [Certain].
- **Edge cases the output must handle:**
  - no vowels (the whole string);
  - every character a single vowel;
  - the best substring starts at index 0.

**Common wrong turn here:** forgetting the empty prefix (mask 0 at index −1).

## 3. Brute force
For each start, extend the end while updating a parity mask; record lengths where the mask is 0. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** recounting vowels for every substring, O(n^3).

## 4. Target complexity
O(n) time, O(32) space [Certain].

**Common wrong turn here:** storing every index per mask.

## 5. Redundancy
> Each start rescans the string, though the parity of vowel counts in s[i:j] is the XOR of the prefix masks at i and j, so a substring is valid exactly when both prefixes have the same mask, and only the first index of each mask matters for the longest one.

**Common wrong turn here:** "scans repeat" without the prefix-XOR equality.

## 6. Tool and invariant
> Scan with a 5-bit mask of vowel parities; `first[mask]` is the earliest prefix index with that mask (first[0] = −1); at each j the best substring ending at j has length j − first[mask].

**Common wrong turn here:** updating first[mask] on every visit, which keeps the latest index instead of the earliest.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `first = {0: −1}`, `mask = 0`, `best = 0`.
2. For each j: flip the vowel's bit; if mask seen, update best with j − first[mask], else store j.
3. Return best.

| Input | Expected | What it catches |
|---|---|---|
| `s = "eleetminicoworoep"` | `13` | the ordinary case |
| `s = "leetcodeisgreat"` | `5` | vowels everywhere |
| `s = "bcbcbc"` | `6` | no vowels |
| `s = "a"` | `0` | one vowel |
| `s = "aa"` | `2` | from index 0 |
| `s = "aeiou"` | `0` | only odd vowels |

**Common wrong turn here:** no test without vowels.

## If you got stuck
- **At step 3:** a comprehension gap. Write the parity mask after each character of "eleet".
- **At step 5:** the real algorithmic difficulty. Equal prefix masks mean an all-even substring between them.
- **At step 7:** an implementation problem. Seed mask 0 at index −1; keep only first occurrences.
