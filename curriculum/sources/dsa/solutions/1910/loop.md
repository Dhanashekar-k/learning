# 1910. Remove All Occurrences of a Substring: model 7-step loop

[LeetCode 1910](https://leetcode.com/problems/remove-all-occurrences-of-a-substring/) · Day 37, optional · Tools allowed: Days 1 to 37 (prefix function, rolling hash and Z, Day 37)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ |s|, |part| ≤ 1000 [Likely].
- A stack with an end check is O(n · m); with KMP states O(n + m) [Certain].

**Common wrong turn here:** removing every occurrence in one pass (removals create new occurrences).

## 2. Contract
- **Input:** `s`, `part`.
- **Output:** s after repeatedly removing the leftmost occurrence of part [Certain].
- **Edge cases the output must handle:**
  - removal creates a new occurrence;
  - part absent;
  - s equals part.

**Common wrong turn here:** removing the rightmost occurrence first (same result here, but say why).

## 3. Brute force
Repeat: find the leftmost occurrence and cut it out. Time O(n² · m / m) ≈ O(n²) with slicing, space O(n) [Certain].

**Common wrong turn here:** replacing all occurrences at once.

## 4. Target complexity
O(n + m) [Certain].

**Common wrong turn here:** O(n · m) with a plain stack (fine at this size).

## 5. Redundancy
> Rescanning the whole string after each removal repeats comparisons, though processing characters left to right on a stack means every new occurrence ends at the top, so only the top needs checking.

**Common wrong turn here:** not naming the stack top.

## 6. Tool and invariant
> The stack holds the processed prefix with all occurrences removed; with KMP, states[i] is the match length of part against the stack's first i characters, so an occurrence completes exactly when the state reaches m.

**Common wrong turn here:** not restoring the KMP state after popping m characters.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Prefix function of part.
2. Push characters with their KMP state; when the state hits m, pop m characters and m states.
3. Join the stack.

| Input | Expected | What it catches |
|---|---|---|
| `s = "daabcbaabcbc", part = "abc"` | `"dab"` | the ordinary case |
| `s = "axxxxyyyyb", part = "xy"` | `"ab"` | nested removals |
| `s = "abc", part = "abc"` | `""` | everything removed |
| `s = "aaa", part = "b"` | `"aaa"` | absent |

**Common wrong turn here:** no nested-removal test.

## If you got stuck
- **At step 3:** a comprehension gap. Remove step by step in the second test.
- **At step 5:** the real algorithmic difficulty. Where can a new occurrence appear after a removal?
- **At step 7:** an implementation problem. Keep the KMP state per stack entry.
