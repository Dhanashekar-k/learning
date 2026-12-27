# 2486. Append Characters to String to Make Subsequence: model 7-step loop

[LeetCode 2486](https://leetcode.com/problems/append-characters-to-string-to-make-subsequence/) · Day 5, mixed (unlabelled practice) · Best tool: two pointers walking two sequences, taught on Day 4.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Both strings have length up to 10^5; lowercase letters [Likely].
- Testing each prefix of `t` separately against `s` is O(|t|·|s|) = 10^10; one joint pass is O(|s| + |t|) [Certain].

**Common wrong turn here:** reading "append" as "insert anywhere", which is a different (edit-distance-like) problem.

## 2. Contract
- **Input:** strings `s` and `t`.
- **Output:** the minimum number of characters to append to the end of `s` so that `t` becomes a subsequence of the result [Certain].
- **Edge cases the output must handle:**
  - `t` already a subsequence: 0;
  - no character of `t` matches: `len(t)`;
  - `t` longer than `s`;
  - `t`'s first letter occurring only late in `s`.

**Common wrong turn here:** counting the characters of `t` missing from `s` as a multiset, which ignores order.

## 3. Brute force
For each prefix length p of `t` from longest to shortest, test whether `t[:p]` is a subsequence of `s` with a scan; the answer is `len(t) − p` for the first that is. Time O(|t|·|s|), space O(1) [Certain].

**Common wrong turn here:** testing substrings instead of subsequences.

## 4. Target complexity
O(|s| + |t|) [Certain].

**Common wrong turn here:** binary-searching on p (O(|s| log |t|)); valid, because being a subsequence is monotone in p, but one greedy pass is simpler.

## 5. Redundancy
> The brute force rescans `s` from the start for every candidate prefix of `t`, though one greedy scan of `s` finds the longest matchable prefix directly.

**Common wrong turn here:** "it compares characters twice"; the waste is whole rescans.

## 6. Tool and invariant
> Two pointers, `i` over `s` and `j` over `t`, advancing `j` whenever `s[i] == t[j]`: after reading `s[:i]`, `j` is the length of the longest prefix of `t` that is a subsequence of `s[:i]`, because matching each character of `t` at its earliest possible position never hurts later matches.

**Common wrong turn here:** advancing `i` only on a match, which stalls on the first mismatch.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `j = 0`.
2. For each character `c` of `s`: if `j < len(t)` and `c == t[j]`, increment `j`.
3. Return `len(t) − j`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "coaching", t = "coding"` | `4` | the ordinary case |
| `s = "abcde", t = "a"` | `0` | already a subsequence |
| `s = "z", t = "abcde"` | `5` | nothing matches |
| `s = "aaa", t = "aaaa"` | `1` | `t` longer than `s` |
| `s = "abc", t = "cab"` | `2` | order matters: only "c" matches |
| `s = "ba", t = "ab"` | `1` | an early `b` must be skipped |

**Common wrong turn here:** forgetting the `j < len(t)` guard, which indexes past the end of `t`.

## If you got stuck
- **At step 3:** a comprehension gap. Write which letters of "coding" can be found in order inside "coaching"; the rest must be appended.
- **At step 5:** the real algorithmic difficulty. The greedy claim: match each letter of `t` as early as possible. Convince yourself with an exchange argument: a later match leaves fewer characters of `s` for the rest.
- **At step 7:** an implementation problem. `i` advances every step, `j` only on a match.
