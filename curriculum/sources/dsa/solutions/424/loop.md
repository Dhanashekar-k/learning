# 424. Longest Repeating Character Replacement: model 7-step loop

[LeetCode 424](https://leetcode.com/problems/longest-repeating-character-replacement/) · Day 5, core · Tools allowed: Days 1 to 5 (variable-size sliding window with counts).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Length up to 10^5; uppercase English letters only; 0 ≤ k ≤ n [Likely].
- Checking all substrings is O(n^2) (with incremental counts) = 5·10^9: too slow. O(26·n) fits [Certain].
- 26 letters means recomputing a maximum over the counts costs O(26) [Certain].

**Common wrong turn here:** thinking k replacements must be used; "at most k".

## 2. Contract
- **Input:** a string `s` and an integer `k`.
- **Output:** the length of the longest substring that can be made of one repeated letter by changing at most k of its characters [Certain].
- **Edge cases the output must handle:**
  - k = 0: the longest run of one letter;
  - k ≥ number of minority letters overall: the whole string;
  - one character;
  - all letters different (`"ABCD"`, k = 0: 1).

**Common wrong turn here:** allowing replacements only with letters already in the window being of one kind; the target letter is whichever is most frequent in the window.

## 3. Brute force
For each start, extend to the right keeping 26 counts and the window's maximum count; the window is valid while `length − maxCount ≤ k`. Time O(n^2), space O(26) [Certain].

**Common wrong turn here:** recomputing counts from scratch for each substring, which makes the brute force cubic.

## 4. Target complexity
O(n) (O(26·n) is fine) [Certain].

**Common wrong turn here:** trying one window per target letter first without checking the cost; that is O(26·n) and acceptable, but it is a different idea from the single window.

## 5. Redundancy
> The brute force rechecks every substring from scratch, though validity (`length − maxCount ≤ k`) is monotone, so once a window starting at `l` is invalid every longer one is too and the left edge never moves back.

**Common wrong turn here:** saying "it recounts letters"; incremental counting fixes that and the brute force is still quadratic.

## 6. Tool and invariant
> A window `[l, r]` with letter counts: after adding `s[r]`, move `l` right while `(r − l + 1) − max(counts) > k`; then `[l, r]` is the longest valid window ending at `r`.

**Common wrong turn here:** shrinking until the window holds a single letter, which forgets that up to k characters may differ.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `counts = [0] * 26`, `l = 0`, `best = 0`.
2. For each `r`: increment the count of `s[r]`.
3. While the window length minus the largest count exceeds `k`: decrement the count of `s[l]`, advance `l`.
4. Record `best = max(best, r − l + 1)`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "ABAB", k = 2` | `4` | the whole string |
| `s = "AABABBA", k = 1` | `4` | the ordinary case |
| `s = "A", k = 0` | `1` | one character |
| `s = "ABCD", k = 0` | `1` | k = 0, all different |
| `s = "ABBB", k = 0` | `3` | k = 0 is the longest run |
| `s = "BAAAB", k = 2` | `5` | the majority letter is in the middle |

**Common wrong turn here:** computing validity from the count of `s[r]` instead of the window's maximum count.

## If you got stuck
- **At step 3:** a comprehension gap. For one window, the number of changes needed is its length minus its most frequent letter's count; write that for a few windows of the second example.
- **At step 5:** the real algorithmic difficulty. The lesson's derive question: is the validity test monotone? Yes, so a sliding window applies.
- **At step 7:** an implementation problem. The validity test uses the maximum over all 26 counts; use `while` to shrink.
