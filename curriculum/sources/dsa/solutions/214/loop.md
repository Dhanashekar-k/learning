# 214. Shortest Palindrome: model 7-step loop

[LeetCode 214](https://leetcode.com/problems/shortest-palindrome/) · Day 37 · Tools allowed: Days 1 to 37 (prefix function and rolling hash, Day 37).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 ≤ len(s) ≤ 5·10^4, lowercase [Likely].
- Checking every prefix for being a palindrome is O(n^2) = 2.5·10^9 worst case: too slow. KMP on a combined string is O(n) [Certain].

**Common wrong turn here:** appending characters at the end (only adding in front is allowed).

## 2. Contract
- **Input:** `s`.
- **Output:** the shortest palindrome formed by adding characters in front of s [Certain].
- **Edge cases the output must handle:**
  - empty string;
  - s already a palindrome;
  - only the first character is a palindromic prefix.

**Common wrong turn here:** returning just the added characters.

## 3. Brute force
Find the longest prefix of s that is a palindrome by testing lengths from n down; prepend the reverse of the rest. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** searching for the longest palindromic substring anywhere.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** Manacher just to test prefixes (works, but heavier than needed).

## 5. Redundancy
> Testing each prefix separately re-compares the same characters, though the longest palindromic prefix is the longest prefix of s that equals a suffix of reverse(s), which the prefix function of s + "#" + reverse(s) gives in one pass.

**Common wrong turn here:** missing the reduction to a border problem.

## 6. Tool and invariant
> Let t = s + "#" + s[::−1]; π[−1] of t is the length L of the longest palindromic prefix of s; the answer is `s[L:][::−1] + s`.

**Common wrong turn here:** omitting the separator, so the border can run across both halves.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Build t and its prefix function.
2. `L = π[−1]`.
3. Return `s[L:][::−1] + s`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "aacecaaa"` | `"aaacecaaa"` | the ordinary case |
| `s = "abcd"` | `"dcbabcd"` | only one character is a palindromic prefix |
| `s = ""` | `""` | empty |
| `s = "aba"` | `"aba"` | already a palindrome |
| `s = "ab"` | `"bab"` | two characters |

**Common wrong turn here:** no empty-string test.

## If you got stuck
- **At step 3:** a comprehension gap. What is the longest palindromic prefix of "aacecaaa"?
- **At step 5:** the real algorithmic difficulty. A palindromic prefix of s reads the same as a suffix of reverse(s).
- **At step 7:** an implementation problem. Put a separator between s and its reverse.
