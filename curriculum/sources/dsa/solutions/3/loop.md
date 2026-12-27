# 3. Longest Substring Without Repeating Characters: model 7-step loop

[LeetCode 3](https://leetcode.com/problems/longest-substring-without-repeating-characters/) · Day 5, core · Tools allowed: Days 1 to 5 (sliding windows with a hash map or set).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Length between 0 and 5·10^4; English letters, digits, symbols and spaces [Likely].
- Checking all substrings is O(n^2) to O(n^3); O(n) or O(n·σ) with σ ≈ 95 printable characters fits [Certain].
- A substring without repeats is at most σ long, which bounds any per-start scan [Certain].

**Common wrong turn here:** assuming lowercase letters only and using a 26-slot array; spaces and symbols occur.

## 2. Contract
- **Input:** a string `s`.
- **Output:** the length of the longest contiguous substring with all characters distinct [Certain].
- **Edge cases the output must handle:**
  - the empty string: 0;
  - one character repeated (`"bbbbb"`): 1;
  - a space counts as a character (`" "`: 1);
  - a repeat whose earlier copy is already outside the window (`"abba"`).

**Common wrong turn here:** answering for a subsequence rather than a substring (`"pwwkew"` has the subsequence "pwke" but the answer is 3).

## 3. Brute force
For every start, extend to the right with a set until a repeat appears; keep the longest. Time O(n·min(n, σ)), space O(σ) [Certain]. (Checking every substring separately would be O(n^3).)

**Common wrong turn here:** rebuilding a set for every (start, end) pair, which turns the brute force cubic.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** dismissing O(n·σ) without noticing σ ≈ 95; it would pass, but the window is the general method.

## 5. Redundancy
> The brute force restarts from every left edge and rescans characters it already knows are distinct.

**Common wrong turn here:** naming the set operations as the waste; they are O(1), the restarts are the cost.

## 6. Tool and invariant
> A window `[l, r]` with no repeated character, plus a map from each character to its last index: when `s[r]` was last seen at or after `l`, jump `l` to one past that index, and then the window is the longest repeat-free substring ending at `r`.

**Common wrong turn here:** jumping `l` to `last[c] + 1` even when that index is before `l`, which moves the window backwards (`"abba"` gives 3).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `last = {}`, `l = 0`, `best = 0`.
2. For each `r` with character `c`: if `c` is in `last` and `last[c] >= l`, set `l = last[c] + 1`.
3. Set `last[c] = r`; record `best = max(best, r − l + 1)`.
4. Return `best`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "abcabcbb"` | `3` | the ordinary case |
| `s = "bbbbb"` | `1` | one repeated character |
| `s = "pwwkew"` | `3` | substring, not subsequence |
| `s = ""` | `0` | empty input |
| `s = " "` | `1` | a space is a character |
| `s = "abba"` | `2` | a stale index must not move `l` backwards |

**Common wrong turn here:** updating `best` before moving `l`, which records a window that contains the repeat.

## If you got stuck
- **At step 3:** a comprehension gap. Mark the longest repeat-free substring of `"pwwkew"` by hand and say why "pwke" does not count.
- **At step 5:** the real algorithmic difficulty. When a repeat appears at `r`, every start at or before its earlier copy is now invalid for all later ends too, so the left edge never needs to move back.
- **At step 7:** an implementation problem. The `last[c] >= l` guard (or `l = max(l, last[c] + 1)`) is the whole difficulty; test `"abba"`.
