# 383. Ransom Note: model 7-step loop

[LeetCode 383](https://leetcode.com/problems/ransom-note/) · Day 2, drill · Tools allowed: what Days 1 and 2 teach (complexity budgets, Python's `dict`, `Counter`, lists and their costs).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Both strings have length up to 10^5, lowercase English letters only [Likely].
- O(n·m) = 10^10 is far too slow; 26 letters allow a fixed-size count array [Certain].

**Common wrong turn here:** treating it like substring search; order does not matter at all.

## 2. Contract
- **Input:** strings `ransomNote` and `magazine`.
- **Output:** `True` if the note can be spelled using each magazine letter at most once [Certain].
- **Edge cases the output must handle:**
  - a letter the magazine lacks entirely;
  - a letter the magazine has, but too few times (`"aa"` from `"ab"`);
  - the magazine shorter than the note;
  - extra magazine letters are fine.

**Common wrong turn here:** requiring the two strings to be anagrams; the magazine may have leftovers.

## 3. Brute force
For each note letter, search a list copy of the magazine for an unused copy and remove it; fail when none is found. Time O(n·m), space O(m) [Certain].

**Common wrong turn here:** checking `c in magazine` without consuming, which reuses one letter for every copy in the note.

## 4. Target complexity
O(n + m) [Certain].

**Common wrong turn here:** sorting both strings and merging, which fits but is O((n + m) log) for no benefit.

## 5. Redundancy
> The brute force searches the magazine again for every note letter, though only how many copies of each letter remain matters.

**Common wrong turn here:** saying "list removal is the waste"; the repeated search is.

## 6. Tool and invariant
> Count the magazine's letters, then spend one count per note letter; at every moment the count of a letter is the supply still unused, and the note is buildable exactly when no count goes below zero.

**Common wrong turn here:** counting the note instead and comparing totals, which hides which letter ran out.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Count the magazine's letters (26 slots or a dict).
2. For each note letter: decrement its count; if it drops below zero, return `False`.
3. Return `True`.

| Input | Expected | What it catches |
|---|---|---|
| `ransomNote = "a", magazine = "b"` | `False` | a missing letter |
| `ransomNote = "aa", magazine = "ab"` | `False` | not enough copies |
| `ransomNote = "aa", magazine = "aab"` | `True` | leftovers are fine |
| `ransomNote = "abc", magazine = "cba"` | `True` | order does not matter |
| `ransomNote = "aaa", magazine = "aa"` | `False` | magazine shorter than the note |

**Common wrong turn here:** passing the arguments in the wrong order (note and magazine swapped) and then testing only symmetric cases.

## If you got stuck
- **At step 3:** a comprehension gap. Decide whether letter order matters (it does not) and whether leftovers are allowed (they are).
- **At step 5:** the real algorithmic difficulty. Once you see that only counts matter, the tool is a count table.
- **At step 7:** an implementation problem. Decrement first, then test for a negative count; or test `cnt[c] == 0` before decrementing. Mixing the two is the usual off-by-one.
