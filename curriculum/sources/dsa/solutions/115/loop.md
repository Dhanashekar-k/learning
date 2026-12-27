# 115. Distinct Subsequences: model 7-step loop

[LeetCode 115](https://leetcode.com/problems/distinct-subsequences/) · Day 35, coverage set · Tools allowed: Days 1 to 35 (two-string counting DP, Day 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s), len(t) ≤ 1000; English letters; the answer fits a 32-bit integer [Likely].
- O(m·n) = 10^6 cells [Certain].

**Common wrong turn here:** counting distinct strings instead of distinct sets of positions.

## 2. Contract
- **Input:** `s`, `t`.
- **Output:** the number of ways to choose positions in s whose characters, in order, spell t [Certain].
- **Edge cases the output must handle:**
  - t longer than s (0);
  - t a single character (its count in s);
  - no match.

**Common wrong turn here:** swapping the roles of the strings; positions are chosen in s to spell t.

## 3. Brute force
`count(i, j)`: skip s[i], plus, if s[i] == t[j], use it and advance both. Plain recursion. Time O(2^m), space O(m) [Certain].

**Common wrong turn here:** forcing a match whenever the characters agree (must also allow skipping).

## 4. Target complexity
O(m·n) time, O(n) space [Certain].

**Common wrong turn here:** a full table when one row suffices.

## 5. Redundancy
> The recursion counts completions of the same (i, j) pair through many different choices of earlier positions, though that count depends only on the pair, so one number per pair suffices.

**Common wrong turn here:** "branches repeat" without naming (i, j).

## 6. Tool and invariant
> `ways[j]` = number of ways to form `t[:j]` from the processed prefix of s; for each character c of s, for j from n down to 1, `ways[j] += ways[j − 1]` when `t[j − 1] == c`, with `ways[0] = 1`.

**Common wrong turn here:** iterating j upward, which uses one character of s twice.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `ways = [1] + [0] · n`.
2. For each c in s, j from n down to 1: add `ways[j − 1]` when `t[j − 1] == c`.
3. Return `ways[n]`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "rabbbit", t = "rabbit"` | `3` | the ordinary case |
| `s = "babgbag", t = "bag"` | `5` | many overlaps |
| `s = "a", t = "b"` | `0` | no match |
| `s = "abc", t = "abcd"` | `0` | t longer than s |
| `s = "aaa", t = "a"` | `3` | single character |
| `s = "aaa", t = "aa"` | `3` | repeated characters, downward loop needed |

**Common wrong turn here:** no test where an upward loop double-counts.

## If you got stuck
- **At step 3:** a comprehension gap. Mark the three ways in "rabbbit".
- **At step 5:** the real algorithmic difficulty. For each character of s: use it for t[j − 1] or skip it.
- **At step 7:** an implementation problem. Loop j downward.
