# 647. Palindromic Substrings: model 7-step loop

[LeetCode 647](https://leetcode.com/problems/palindromic-substrings/) · Day 35, coverage set · Tools allowed: Days 1 to 35 (two pointers, Day 4; palindrome DP, Day 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 1000, lowercase [Likely].
- Checking every substring is O(n^3) = 10^9; center expansion is O(n^2) [Certain].

**Common wrong turn here:** counting distinct palindromes; equal substrings at different positions count separately.

## 2. Contract
- **Input:** `s`.
- **Output:** the number of substrings (by position) that are palindromes [Certain].
- **Edge cases the output must handle:**
  - one character (1);
  - all equal characters (n(n + 1)/2);
  - even-length palindromes.

**Common wrong turn here:** missing even centers.

## 3. Brute force
Check every substring by comparing it with its reverse. Time O(n^3), space O(n) [Certain].

**Common wrong turn here:** forgetting single characters.

## 4. Target complexity
O(n^2) time, O(1) space; O(n) with Manacher [Certain].

**Common wrong turn here:** an O(n^2) boolean table when O(1) space works.

## 5. Redundancy
> Checking each substring separately repeats the comparisons of its inner part, though every palindrome extends one at the same center, so expanding from each center counts them in one pass per center.

**Common wrong turn here:** "checks repeat" without the center idea.

## 6. Tool and invariant
> For each of the 2n − 1 centers, expand while the ends match, adding 1 per successful expansion; each palindrome is counted once, at its own center.

**Common wrong turn here:** counting after the loop instead of per step.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `count = 0`.
2. For each center (i, i) and (i, i + 1), expand and count.
3. Return `count`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "abc"` | `3` | only single letters |
| `s = "aaa"` | `6` | overlapping palindromes |
| `s = "a"` | `1` | one character |
| `s = "abba"` | `6` | even palindromes |
| `s = "aba"` | `4` | odd palindrome |

**Common wrong turn here:** no even-length test.

## If you got stuck
- **At step 3:** a comprehension gap. List the six palindromes of "aaa".
- **At step 5:** the real algorithmic difficulty here is small: palindromes grow from centers.
- **At step 7:** an implementation problem. Two centers per index.
