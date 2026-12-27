# Reverse a String II: model 7-step loop

[Reverse a String II (GeeksforGeeks, Striver A2Z item)](https://www.geeksforgeeks.org/problems/reverse-a-string/1) · Day 3, optional · Tools allowed: Days 1 to 3 (hash maps, sets and counting, Day 3); two indices preview Day 4

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `reverseString(self, s)` returning the reversed string [Unclear].

## 1. Constraints
- 1 ≤ len(s) ≤ 10^5 [Unclear].
- One pass [Certain].

**Common wrong turn here:** building the result with `res = c + res`, which is O(n^2).

## 2. Contract
- **Input:** `s`.
- **Output:** s reversed [Certain].
- **Edge cases the output must handle:**
  - one character;
  - palindrome;
  - spaces and symbols.

**Common wrong turn here:** reversing word order instead of characters.

## 3. Brute force
Prepend characters one at a time. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** assuming string concatenation is O(1) in Python.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster: each character is output.

## 5. Redundancy
> Prepending copies the growing result on every step, though collecting characters in a list (or slicing) builds the reverse in one pass.

**Common wrong turn here:** not naming the copy cost of string concatenation.

## 6. Tool and invariant
> Swap characters at i and j in a list moving inward; or read indices n − 1 down to 0.

**Common wrong turn here:** swapping in a Python string, which is immutable.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Convert to a list.
2. Two-index swap until the indices meet.
3. Join.

| Input | Expected | What it catches |
|---|---|---|
| `s = "Geeks"` | `"skeeG"` | the ordinary case |
| `s = "a"` | `"a"` | one character |
| `s = "ab c"` | `"c ba"` | spaces |
| `s = "racecar"` | `"racecar"` | palindrome |

**Common wrong turn here:** no single-character test.

## If you got stuck
- **At step 3:** a comprehension gap. Reverse 'ab c' by hand.
- **At step 5:** the real algorithmic difficulty. Why is prepending quadratic?
- **At step 7:** an implementation problem. Strings are immutable; use a list.
