# 242. Valid Anagram: model 7-step loop

[LeetCode 242](https://leetcode.com/problems/valid-anagram/) · Day 2, drill · Tools allowed: what Days 1 and 2 teach (complexity budgets, Python's `dict`, `Counter`, lists and `sorted` with their costs).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Both strings have length up to 5·10^4 and contain lowercase English letters only [Likely].
- O(n^2) = 2.5·10^9 is too slow; the 26-letter alphabet makes a fixed-size counting array possible [Certain].

**Common wrong turn here:** missing the alphabet size, which is the strongest hint in the constraints.

## 2. Contract
- **Input:** strings `s` and `t`.
- **Output:** `True` if `t` uses exactly the same letters as `s`, each the same number of times [Certain].
- **Edge cases the output must handle:**
  - different lengths: `False` immediately;
  - same set of letters with different counts (`"aab"`, `"abb"`): `False`;
  - identical strings: `True`;
  - single characters.

**Common wrong turn here:** comparing sets of letters, which ignores counts.

## 3. Brute force
For each character of `s`, find and remove one matching character from a list copy of `t`; fail if none is found, succeed if the list ends empty. Time O(n·m), space O(m) [Certain].

**Common wrong turn here:** finding a match without removing it, so one letter of `t` matches many letters of `s`.

## 4. Target complexity
O(n + m) [Certain].

**Common wrong turn here:** stopping at sorting (O(n log n)); it fits, but a linear count is available and is the drill's point.

## 5. Redundancy
> The brute force searches `t` again for every character of `s`, though only how many of each letter each string has matters.

**Common wrong turn here:** naming the waste as "removing from a list is slow"; even with fast removal, the search per character is the real cost.

## 6. Tool and invariant
> Count letters: add one for each letter of `s` and subtract one for each letter of `t`; the strings are anagrams exactly when every count ends at zero.

**Common wrong turn here:** counting only `s` and checking that each letter of `t` appears in it, which accepts `t = "aaa"` for `s = "abc"`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If the lengths differ, return `False`.
2. Make a 26-slot count array (or a dict); add for `s`, subtract for `t`.
3. Return whether every slot is zero.

| Input | Expected | What it catches |
|---|---|---|
| `s = "anagram", t = "nagaram"` | `True` | the ordinary case |
| `s = "rat", t = "car"` | `False` | different letters, same length |
| `s = "a", t = "ab"` | `False` | different lengths |
| `s = "aab", t = "abb"` | `False` | same letter set, different counts |
| `s = "x", t = "x"` | `True` | single identical characters |

**Common wrong turn here:** skipping the length check and relying on counts alone; that is still correct, but say why (unequal lengths leave a non-zero count).

## If you got stuck
- **At step 3:** a comprehension gap. Write the letter counts of both strings in the first example; the question is whether the two tables are equal.
- **At step 5:** the real algorithmic difficulty. Positions do not matter, only counts; once you say that, counting is the tool.
- **At step 7:** an implementation problem. Usually indexing the array with `ord(c)` instead of `ord(c) - ord('a')`, or forgetting to subtract for `t`.
