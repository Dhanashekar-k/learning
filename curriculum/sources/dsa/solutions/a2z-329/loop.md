# Palindrome partitioning II: model 7-step loop

[Palindrome partitioning II](https://leetcode.com/problems/palindrome-partitioning-ii/) (LeetCode 132, Striver A2Z item) · Day 49 (coverage) · Tools allowed: Days 1 to 49 (palindrome tables, Day 30; DP over prefixes, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 2000; lowercase letters [Likely].
- Enumerating partitions is 2^(n−1); an O(n^2) palindrome table plus O(n^2) DP is 4·10^6 [Certain].

**Common wrong turn here:** checking palindromes with slicing inside the DP, which makes it O(n^3).

## 2. Contract
- **Input:** `s`.
- **Output:** the fewest cuts so every piece is a palindrome [Certain].
- **Edge cases the output must handle:**
  - s already a palindrome (0);
  - all distinct letters (n − 1);
  - one character.

**Common wrong turn here:** returning the number of pieces instead of cuts.

## 3. Brute force
Try every first palindromic piece and recurse on the rest, without memoisation. Time O(2^n · n), space O(n) [Certain].

**Common wrong turn here:** greedy longest-palindrome-first, which fails on "aab" style cases.

## 4. Target complexity
O(n^2) [Certain].

**Common wrong turn here:** interval DP over (i, j) cuts, O(n^3).

## 5. Redundancy
> The recursion re-solves the same suffixes and re-checks the same substrings, though `cuts[i]` for each prefix and `pal[j][i]` for each substring can each be computed once.

**Common wrong turn here:** memoising cuts but not palindrome checks.

## 6. Tool and invariant
> `cuts[i]` = fewest cuts for s[:i+1]; it is 0 if s[0..i] is a palindrome, else min over j ≥ 1 with s[j..i] a palindrome of cuts[j − 1] + 1; pal[j][i] = s[j] == s[i] and (i − j < 2 or pal[j+1][i−1]).

**Common wrong turn here:** filling pal in an order where pal[j+1][i−1] is not ready.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For i from 0 to n − 1, for j from i down to 0, compute pal[j][i].
2. Update cuts[i] from palindromic s[j..i].
3. Return cuts[n − 1].

| Input | Expected | What it catches |
|---|---|---|
| `s = "aab"` | `1` | the ordinary case |
| `s = "a"` | `0` | one character |
| `s = "ab"` | `1` | two distinct |
| `s = "racecar"` | `0` | already a palindrome |
| `s = "abcbm"` | `2` | a palindrome in the middle |

**Common wrong turn here:** no already-a-palindrome test.

## If you got stuck
- **At step 3:** a comprehension gap. Cut "abcbm" by hand.
- **At step 5:** the real algorithmic difficulty. Which two tables remove all repeated work?
- **At step 7:** an implementation problem. Fill pal by increasing i, decreasing j.
