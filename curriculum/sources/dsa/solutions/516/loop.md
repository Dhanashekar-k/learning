# 516. Longest Palindromic Subsequence: model 7-step loop

[LeetCode 516](https://leetcode.com/problems/longest-palindromic-subsequence/) · Day 43 · Tools allowed: Days 1 to 43 (interval DP, Day 43).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 1000, lowercase [Likely].
- The interval DP has about 5·10^5 states with O(1) work each [Certain].

**Common wrong turn here:** finding the longest palindromic substring (contiguous) instead of subsequence.

## 2. Contract
- **Input:** `s`.
- **Output:** the length of the longest subsequence of s that reads the same backwards [Certain].
- **Edge cases the output must handle:**
  - one character (1);
  - all distinct characters (1);
  - all equal characters (n).

**Common wrong turn here:** returning 0 for a string with no repeated letters.

## 3. Brute force
`lps(i, j)`: if s[i] == s[j], `2 + lps(i + 1, j − 1)`, else `max(lps(i + 1, j), lps(i, j − 1))`, by plain recursion. Time O(2^n), space O(n) [Certain].

**Common wrong turn here:** adding 2 when i == j (a single character contributes 1).

## 4. Target complexity
O(n^2) time, O(n) space with a rolling row [Certain].

**Common wrong turn here:** enumerating subsequences.

## 5. Redundancy
> The recursion re-solves the same window (i, j) through many paths, though the answer depends only on the window's two ends, so one value per window, filled from short windows to long, suffices.

**Common wrong turn here:** "branches repeat" without naming the window as the state.

## 6. Tool and invariant
> `dp[i][j]` = longest palindromic subsequence of s[i..j]: 1 if i == j; `dp[i+1][j−1] + 2` if s[i] == s[j]; else `max(dp[i+1][j], dp[i][j−1])`; fill i from n − 1 down and j from i up.

**Common wrong turn here:** filling i upward, which reads dp[i + 1] before it exists.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Rolling arrays `cur` (row i) and `nxt` (row i + 1).
2. For i from n − 1 down: `cur[i] = 1`; for j > i apply the recurrence.
3. Return dp[0][n − 1].

| Input | Expected | What it catches |
|---|---|---|
| `s = "bbbab"` | `4` | the ordinary case |
| `s = "cbbd"` | `2` | short palindrome |
| `s = "a"` | `1` | one character |
| `s = "abcde"` | `1` | all distinct |
| `s = "aaaa"` | `4` | all equal |
| `s = "agbdba"` | `5` | skipping inside |

**Common wrong turn here:** no all-distinct test.

## If you got stuck
- **At step 3:** a comprehension gap. Find "bbbb" inside "bbbab".
- **At step 5:** the real algorithmic difficulty. Compare the two ends of the window.
- **At step 7:** an implementation problem. Fill i downward; handle i == j.
