# Longest common substring: model 7-step loop

[Longest Common Substring (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/longest-common-substring1452/1) · Day 30, optional · Tools allowed: Days 1 to 30 (sequence DP on one or two strings, Day 30)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `longestCommonSubstr(self, s1, s2)` returning the length [Unclear].

## 1. Constraints
- 1 ≤ |s1|, |s2| ≤ 1000 [Unclear].
- O(n · m) = 10^6 with a rolling row [Certain].

**Common wrong turn here:** using the subsequence recurrence (a mismatch must reset to 0, not carry the max).

## 2. Contract
- **Input:** `s1`, `s2`.
- **Output:** the length of the longest common contiguous substring [Certain].
- **Edge cases the output must handle:**
  - no common character (0);
  - one string inside the other;
  - repeated letters.

**Common wrong turn here:** returning the substring instead of its length.

## 3. Brute force
For every pair of start positions, extend while characters match. Time O(n · m · L), space O(1) [Certain].

**Common wrong turn here:** restarting extension from the wrong index.

## 4. Target complexity
O(n · m) [Certain].

**Common wrong turn here:** O((n + m) log) with suffix structures (not needed here).

## 5. Redundancy
> Extending from every start pair re-compares characters already matched from the previous diagonal start, though the match length ending at (i, j) is 1 + the length ending at (i − 1, j − 1).

**Common wrong turn here:** not naming the diagonal recurrence.

## 6. Tool and invariant
> cur[j] = length of the longest common suffix of s1[:i] and s2[:j]; it is prev[j − 1] + 1 on a match and 0 otherwise; the answer is the maximum entry.

**Common wrong turn here:** carrying max(prev[j], cur[j − 1]) on a mismatch.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. prev = zeros of length m + 1.
2. For each i: cur[j] = prev[j − 1] + 1 if s1[i − 1] == s2[j − 1] else 0; track the max.
3. Return the max.

| Input | Expected | What it catches |
|---|---|---|
| `s1 = "ABCDGH", s2 = "ACDGHR"` | `4` | the ordinary case |
| `s1 = "abc", s2 = "acb"` | `1` | subsequence is not substring |
| `s1 = "a", s2 = "b"` | `0` | none |
| `s1 = "aaaa", s2 = "aa"` | `2` | repeats |

**Common wrong turn here:** no test separating substring from subsequence.

## If you got stuck
- **At step 3:** a comprehension gap. Draw the table for 'abc' and 'acb'.
- **At step 5:** the real algorithmic difficulty. What does a mismatch do to a contiguous match?
- **At step 7:** an implementation problem. Reset to 0 on mismatch.
