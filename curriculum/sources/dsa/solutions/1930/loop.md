# 1930. Unique Length-3 Palindromic Subsequences: model 7-step loop

[LeetCode 1930](https://leetcode.com/problems/unique-length-3-palindromic-subsequences/) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 3 ≤ len(s) ≤ 10^5; lowercase letters [Likely].
- Enumerating triples is O(n^3); per outer letter, a set of middles is O(26 · n) [Certain].

**Common wrong turn here:** counting occurrences instead of distinct palindromes.

## 2. Contract
- **Input:** `s`.
- **Output:** the number of distinct strings of the form xyx that appear as subsequences of s [Certain].
- **Edge cases the output must handle:**
  - all letters equal ('aaa' gives 1);
  - no repeated letter (0);
  - the same palindrome found many ways (count once).

**Common wrong turn here:** counting index triples rather than distinct strings.

## 3. Brute force
Collect every s[i] + s[j] + s[k] with i < j < k and s[i] == s[k] in a set. Time O(n^3), space O(1) (at most 676 strings) [Certain].

**Common wrong turn here:** requiring the middle letter to differ from the outer letter.

## 4. Target complexity
O(26 · n) [Certain].

**Common wrong turn here:** O(n^2) over pairs of equal letters.

## 5. Redundancy
> Triples revisit the same outer letter many times, though for each letter x only its first and last positions matter: every distinct middle letter strictly between them gives one palindrome.

**Common wrong turn here:** not reducing to first and last occurrence.

## 6. Tool and invariant
> For each letter x with first index f and last index l, the palindromes x?x are exactly the distinct letters in s[f+1 : l].

**Common wrong turn here:** using s[f : l + 1], which counts x itself as a middle even when it occurs only twice.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. First and last index of each letter.
2. For each letter with l − f ≥ 2, add the size of set(s[f + 1:l]).
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `s = "aabca"` | `3` | the ordinary case |
| `s = "adc"` | `0` | no repeats |
| `s = "bbcbaba"` | `4` | several outer letters |
| `s = "aaa"` | `1` | all equal |
| `s = "abab"` | `2` | overlapping outer letters |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. List the palindromes in 'aabca'.
- **At step 5:** the real algorithmic difficulty. Why do only the first and last occurrences of x matter?
- **At step 7:** an implementation problem. Slice strictly between f and l.
