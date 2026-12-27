# 131. Palindrome Partitioning: model 7-step loop

[LeetCode 131](https://leetcode.com/problems/palindrome-partitioning/) · Day 20, core · Tools allowed: Days 1 to 20 (backtracking over cut positions, Day 20).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Length 1 to 16, lowercase letters [Likely].
- There are 2^(n−1) ways to cut (32768 at n = 16), and for `"aaaa..."` every one is valid, so the output itself can be that large: exponential time is unavoidable [Certain].

**Common wrong turn here:** looking for a polynomial algorithm; that is the minimum-cut problem (132), not this one.

## 2. Contract
- **Input:** a string `s`.
- **Output:** every way to split s into contiguous pieces that are all palindromes, any order [Certain].
- **Edge cases the output must handle:**
  - one character;
  - all characters equal (every split works);
  - no palindrome longer than one character.

**Common wrong turn here:** returning only the split into single characters.

## 3. Brute force
Try all 2^(n−1) cut masks; keep a split if every piece is a palindrome. Time O(n·2^n), space O(n) besides the output [Certain].

**Common wrong turn here:** generating subsequences instead of contiguous pieces.

## 4. Target complexity
O(n·2^n) worst case, but proportional to the number of valid partitions in practice [Certain].

**Common wrong turn here:** re-checking each candidate piece character by character every time it appears.

## 5. Redundancy
> The brute force builds splits whose first piece is already not a palindrome, though a split can only succeed if each piece is, so the search can choose the next piece only among palindromic prefixes of the remaining string.

**Common wrong turn here:** "too many splits" without pruning on the next piece.

## 6. Tool and invariant
> Backtracking over the start index: `path` partitions `s[:start]` into palindromes; for each end in `start..n−1` with `s[start:end+1]` a palindrome, append it and recurse from `end + 1`; at `start == n` record a copy.

**Common wrong turn here:** recursing from `start + 1` instead of `end + 1`, which overlaps pieces.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `go(start)`: if `start == n`, record `path[:]`.
2. For `end` from start to n − 1: if `s[start:end+1]` is a palindrome, append it, `go(end + 1)`, pop.
3. `go(0)`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "aab"` | `[["a", "a", "b"], ["aa", "b"]]` | the ordinary case |
| `s = "a"` | `[["a"]]` | one character |
| `s = "ab"` | `[["a", "b"]]` | only singles |
| `s = "aaa"` | `[["a", "a", "a"], ["a", "aa"], ["aa", "a"], ["aaa"]]` | every split valid |
| `s = "aba"` | `[["a", "b", "a"], ["aba"]]` | an odd-length palindrome |

**Common wrong turn here:** comparing order; the checker sorts.

## If you got stuck
- **At step 3:** a comprehension gap. Write all splits of `"aab"` and cross out the invalid ones.
- **At step 5:** the real algorithmic difficulty here is small: choose the next palindromic piece, then recurse on the rest.
- **At step 7:** an implementation problem. Recurse from `end + 1`; precompute a palindrome table to avoid repeated checks.
