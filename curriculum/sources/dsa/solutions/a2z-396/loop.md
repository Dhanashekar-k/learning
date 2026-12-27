# Palindrome Check: model 7-step loop

[Palindrome Check (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/check-palindrome--141628/1) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3); two indices preview Day 4

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `isPalindrome(self, s)` comparing characters exactly (no case folding, no skipping) [Unclear].

## 1. Constraints
- 1 ≤ len(s) ≤ 10^5 [Unclear].
- n / 2 comparisons [Certain].

**Common wrong turn here:** ignoring case or punctuation when the task compares exactly (that is LeetCode 125).

## 2. Contract
- **Input:** `s`.
- **Output:** `True` if s equals its reverse [Certain].
- **Edge cases the output must handle:**
  - one character;
  - even length;
  - mismatch in the middle.

**Common wrong turn here:** returning True for an empty comparison loop when s has a mismatch at the ends.

## 3. Brute force
Build the reverse and compare. Time O(n), space O(n) [Certain].

**Common wrong turn here:** comparing s with sorted(s).

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Building the reverse copies the whole string, though comparing mirrored characters from both ends needs only two indices and can stop at the first mismatch.

**Common wrong turn here:** no time redundancy in the worst case; the gain is memory and early exit.

## 6. Tool and invariant
> Everything outside [i, j] matches its mirror; compare s[i] and s[j] and move inward.

**Common wrong turn here:** moving only one index.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. i, j = 0, n − 1.
2. While i < j: mismatch → False; move inward.
3. Return True.

| Input | Expected | What it catches |
|---|---|---|
| `s = "abba"` | `True` | even length |
| `s = "abc"` | `False` | mismatch |
| `s = "a"` | `True` | one character |
| `s = "abxba"` | `True` | odd length |
| `s = "abxya"` | `False` | middle mismatch |

**Common wrong turn here:** no middle-mismatch test.

## If you got stuck
- **At step 3:** a comprehension gap. Compare 'abxya' from both ends.
- **At step 5:** the real algorithmic difficulty. What is known after each matching pair?
- **At step 7:** an implementation problem. Stop when i meets j.
