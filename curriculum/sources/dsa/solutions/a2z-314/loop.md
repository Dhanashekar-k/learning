# Wildcard matching: model 7-step loop

[Wildcard Matching (LeetCode 44, Striver A2Z item)](https://leetcode.com/problems/wildcard-matching/) · Day 30, optional · Tools allowed: Days 1 to 30 (sequence DP on one or two strings, Day 30)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ |s|, |p| ≤ 2000; '?' matches one character, '*' any sequence [Likely].
- DP is O(|s| · |p|) = 4 · 10^6 cells [Certain].

**Common wrong turn here:** regex-style '*' (here it does not apply to the previous character).

## 2. Contract
- **Input:** `s`, `p`.
- **Output:** `True` if p matches all of s [Certain].
- **Edge cases the output must handle:**
  - empty pattern;
  - pattern of only stars;
  - empty string with stars.

**Common wrong turn here:** matching a prefix only.

## 3. Brute force
Recursion: '*' either matches nothing (advance p) or one more character (advance s); '?' and letters advance both. Time exponential with many stars, space O(|s| + |p|) [Certain].

**Common wrong turn here:** letting '*' consume a character when s is exhausted.

## 4. Target complexity
O(|s| · |p|) [Certain].

**Common wrong turn here:** O(|s| + |p|) worst case is not available for this greedy in general.

## 5. Redundancy
> With several stars the recursion tries the same (i, j) positions along many branches, though the answer depends only on (i, j), so a table over suffix positions computes each once.

**Common wrong turn here:** not naming the (i, j) state.

## 6. Tool and invariant
> dp[j] (for the current i) = whether s[i:] matches p[j:]; '*' gives dp_i[j + 1] or dp_{i+1}[j], other symbols need a character match and dp_{i+1}[j + 1].

**Common wrong turn here:** the base row: s exhausted matches only a pattern suffix of stars.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Row for i = |s|: True from the last non-star onward.
2. For i from |s| − 1 down: fill j from |p| − 1 down.
3. Return dp[0] of row 0.

| Input | Expected | What it catches |
|---|---|---|
| `s = "aa", p = "a"` | `False` | prefix only |
| `s = "aa", p = "*"` | `True` | star |
| `s = "cb", p = "?a"` | `False` | mismatch |
| `s = "adceb", p = "*a*b"` | `True` | two stars |
| `s = "acdcb", p = "a*c?b"` | `False` | star then '?' fails |

**Common wrong turn here:** no test with two stars.

## If you got stuck
- **At step 3:** a comprehension gap. Trace the recursion for 'adceb' and '*a*b'.
- **At step 5:** the real algorithmic difficulty. Which (i, j) pairs repeat?
- **At step 7:** an implementation problem. Handle the s-exhausted row first.
