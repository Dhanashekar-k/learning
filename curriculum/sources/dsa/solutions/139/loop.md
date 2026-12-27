# 139. Word Break: model 7-step loop

[LeetCode 139](https://leetcode.com/problems/word-break/) · Day 29 · Tools allowed: Days 1 to 29 (1-D DP over prefixes, Day 29; hash sets, Day 3).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 300; up to 1000 distinct words of length 1 to 20; lowercase only [Likely].
- Plain backtracking is exponential on inputs like "aaaa…ab" with words "a", "aa", "aaa". DP over prefixes is O(n · L) set lookups with L = 20 [Certain].

**Common wrong turn here:** greedy longest-word matching, which fails on "cars" with ["car", "ca", "rs"].

## 2. Contract
- **Input:** `s` and `wordDict`; words may be reused.
- **Output:** `True` if s can be split into a sequence of dictionary words [Certain].
- **Edge cases the output must handle:**
  - no word matches at all;
  - a split that needs a shorter word first;
  - many overlapping partial splits that all fail at the end.

**Common wrong turn here:** forgetting that words can repeat.

## 3. Brute force
Recursively try every dictionary word that is a prefix of the rest of the string. Time exponential in n in the worst case (about 2^n splits), space O(n) [Certain].

**Common wrong turn here:** testing it only on inputs that succeed early.

## 4. Target complexity
O(n · L) substring checks (each O(L) to hash), so O(n · L^2) character work [Certain].

**Common wrong turn here:** checking all O(n^2) substrings of every length when words are at most 20 long.

## 5. Redundancy
> The backtracking re-asks whether the same suffix can be split each time a different split reaches that position, though the answer depends only on the position, so one boolean per index suffices.

**Common wrong turn here:** "too many splits" without naming the start index as the state.

## 6. Tool and invariant
> `ok[i]` is true when the prefix `s[:i]` can be split; `ok[0] = True` and `ok[i]` is true if some word w ends at i with `ok[i − len(w)]` true.

**Common wrong turn here:** off-by-one between "prefix of length i" and "index i".

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `words = set(wordDict)`, `L = max length`, `ok = [True] + [False] · n`.
2. For i = 1..n, for j from max(0, i − L) to i − 1: if `ok[j]` and `s[j:i] in words`, set `ok[i]` and stop.
3. Return `ok[n]`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "leetcode", wordDict = ["leet", "code"]` | `True` | the ordinary case |
| `s = "applepenapple", wordDict = ["apple", "pen"]` | `True` | word reuse |
| `s = "catsandog", wordDict = ["cats", "dog", "sand", "and", "cat"]` | `False` | partial splits that fail |
| `s = "cars", wordDict = ["car", "ca", "rs"]` | `True` | greedy longest fails |
| `s = "aaaaaaaaaaaaaaaaaaaab", wordDict = ["a", "aa", "aaa", "aaaa"]` | `False` | exponential backtracking |
| `s = "a", wordDict = ["b"]` | `False` | nothing matches |

**Common wrong turn here:** no failing input with many partial splits.

## If you got stuck
- **At step 3:** a comprehension gap. Split "catsandog" every way you can.
- **At step 5:** the real algorithmic difficulty. Whether the suffix from index j can be finished does not depend on how you got to j.
- **At step 7:** an implementation problem. ok has n + 1 entries; ok[0] is true.
