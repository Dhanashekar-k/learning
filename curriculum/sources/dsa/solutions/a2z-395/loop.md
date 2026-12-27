# Longest Common Prefix: model 7-step loop

[Longest Common Prefix (LeetCode 14, Striver A2Z item)](https://leetcode.com/problems/longest-common-prefix/) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(strs) ≤ 200; each string up to 200 characters [Likely].
- Column-by-column scanning is O(total characters) [Certain].

**Common wrong turn here:** comparing only the first two strings.

## 2. Contract
- **Input:** `strs`.
- **Output:** the longest prefix shared by every string [Certain].
- **Edge cases the output must handle:**
  - an empty string in the list ("");
  - one string (itself);
  - no common first letter.

**Common wrong turn here:** returning the common substring rather than prefix.

## 3. Brute force
Try every prefix of strs[0] from longest to shortest and test it against all strings. Time O(L^2 · k), space O(L) [Certain].

**Common wrong turn here:** testing prefixes from shortest to longest and returning the first match.

## 4. Target complexity
O(S) for S total characters [Certain].

**Common wrong turn here:** a trie, which works but is heavier than needed.

## 5. Redundancy
> Testing each prefix against every string recompares the same leading characters for every length, though scanning column by column stops at the first column where the strings disagree.

**Common wrong turn here:** not naming the column scan.

## 6. Tool and invariant
> All strings agree on columns 0..i − 1; compare column i across strings and stop at a mismatch or the end of the shortest string.

**Common wrong turn here:** indexing past the end of a shorter string.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. For i in range(len(strs[0])):
2. if any string is too short or differs at i, return strs[0][:i].
3. Return strs[0].

| Input | Expected | What it catches |
|---|---|---|
| `strs = ["flower", "flow", "flight"]` | `"fl"` | the ordinary case |
| `strs = ["dog", "racecar", "car"]` | `""` | no common prefix |
| `strs = ["abc"]` | `"abc"` | one string |
| `strs = ["ab", ""]` | `""` | an empty string |
| `strs = ["aa", "aa"]` | `"aa"` | identical |

**Common wrong turn here:** no empty-string test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the three strings of the first test in a column.
- **At step 5:** the real algorithmic difficulty. Where does the column scan stop?
- **At step 7:** an implementation problem. Guard against shorter strings.
