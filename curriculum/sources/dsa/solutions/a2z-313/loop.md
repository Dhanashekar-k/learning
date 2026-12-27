# Shortest common supersequence: model 7-step loop

[Shortest Common Supersequence (LeetCode 1092, Striver A2Z item)](https://leetcode.com/problems/shortest-common-supersequence/) · Day 30, optional · Tools allowed: Days 1 to 30 (sequence DP on one or two strings, Day 30)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ |str1|, |str2| ≤ 1000 [Likely].
- LCS table O(n · m) = 10^6, then an O(n + m) walk [Certain].

**Common wrong turn here:** concatenating and removing duplicates.

## 2. Contract
- **Input:** `str1`, `str2`.
- **Output:** a shortest string with both as subsequences (any one) [Certain].
- **Edge cases the output must handle:**
  - equal strings;
  - no common letter (concatenation);
  - one inside the other.

**Common wrong turn here:** returning the length instead of a string.

## 3. Brute force
Recursion building the string: equal heads → take once; else the shorter of taking either head. Time exponential, space O(n + m) [Certain].

**Common wrong turn here:** taking both heads on a match.

## 4. Target complexity
O(n · m) [Certain].

**Common wrong turn here:** nothing much faster in general.

## 5. Redundancy
> The recursion rebuilds strings for the same suffix pairs, though the LCS table tells, for every (i, j), which head to take, so one walk reconstructs a shortest supersequence.

**Common wrong turn here:** not naming the walk over the LCS table.

## 6. Tool and invariant
> Walking from (n, m): on equal characters emit once and move diagonally; otherwise emit the character of the side whose LCS is larger after dropping it; length = n + m − LCS.

**Common wrong turn here:** emitting characters in forward order without reversing.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Full LCS table.
2. Walk back from (n, m), emitting characters; append leftovers.
3. Reverse.

| Input | Expected | What it catches |
|---|---|---|
| `str1 = "abac", str2 = "cab"` | `"cabac"` | the ordinary case (any shortest accepted) |
| `str1 = "aaaaaaaa", str2 = "aaaaaaaa"` | `"aaaaaaaa"` | equal |
| `str1 = "a", str2 = "b"` | `"ab"` | nothing common |
| `str1 = "abc", str2 = "def"` | `"abcdef"` | concatenation |

**Common wrong turn here:** no equal-strings test.

## If you got stuck
- **At step 3:** a comprehension gap. Find an LCS of 'abac' and 'cab'.
- **At step 5:** the real algorithmic difficulty. How long must the answer be?
- **At step 7:** an implementation problem. Walk the table backward.
