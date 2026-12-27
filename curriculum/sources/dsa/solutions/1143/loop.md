# 1143. Longest Common Subsequence: model 7-step loop

[LeetCode 1143](https://leetcode.com/problems/longest-common-subsequence/) · Day 30 · Tools allowed: Days 1 to 30 (two-string DP, Day 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(text1), len(text2) ≤ 1000, lowercase [Likely].
- O(m·n) = 10^6 table cells is the target; anything exponential is out [Certain].

**Common wrong turn here:** matching characters greedily left to right.

## 2. Contract
- **Input:** `text1`, `text2`.
- **Output:** the length of their longest common subsequence (order kept, gaps allowed) [Certain].
- **Edge cases the output must handle:**
  - no common character (0);
  - identical strings;
  - one-character strings.

**Common wrong turn here:** computing the longest common substring (contiguous) instead.

## 3. Brute force
`lcs(i, j)`: if the characters match, `1 + lcs(i + 1, j + 1)`, else `max(lcs(i + 1, j), lcs(i, j + 1))`, by plain recursion. Time O(2^(m+n)) worst case, space O(m + n) [Certain].

**Common wrong turn here:** in the match case, also branching on skipping, which is correct but unnecessary.

## 4. Target complexity
O(m·n) time, O(min(m, n)) space with a rolling row [Certain].

**Common wrong turn here:** keeping the full table when only the length is needed.

## 5. Redundancy
> The recursion reaches the same pair of suffixes through many different skip orders, though the answer for a pair (i, j) depends only on i and j, so one table cell per pair suffices.

**Common wrong turn here:** "branching repeats" without naming the pair of indices as the state.

## 6. Tool and invariant
> `dp[i][j]` = LCS length of `text1[:i]` and `text2[:j]`; if the last characters match it is `dp[i−1][j−1] + 1`, otherwise `max(dp[i−1][j], dp[i][j−1])`.

**Common wrong turn here:** in the rolling-row version, overwriting `dp[j−1]` of the previous row before reading it as the diagonal.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `prev = [0] · (n + 1)`.
2. For each character a of text1: build `cur` left to right from `prev` (diagonal, above) and `cur` (left).
3. Return `prev[n]` after the last row.

| Input | Expected | What it catches |
|---|---|---|
| `text1 = "abcde", text2 = "ace"` | `3` | the ordinary case |
| `text1 = "abc", text2 = "abc"` | `3` | identical |
| `text1 = "abc", text2 = "def"` | `0` | nothing common |
| `text1 = "a", text2 = "a"` | `1` | single characters |
| `text1 = "bsbininm", text2 = "jmjkbkjkv"` | `1` | greedy matching fails |

**Common wrong turn here:** no test where an early greedy match blocks a better one.

## If you got stuck
- **At step 3:** a comprehension gap. Find "ace" inside "abcde".
- **At step 5:** the real algorithmic difficulty. Look at the last characters of the two prefixes.
- **At step 7:** an implementation problem. Keep the diagonal value before overwriting.
