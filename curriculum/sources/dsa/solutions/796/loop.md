# 796. Rotate String: model 7-step loop

[LeetCode 796](https://leetcode.com/problems/rotate-string/) · Day 37 · Tools allowed: Days 1 to 37 (string matching, Day 37).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s), len(goal) ≤ 100, lowercase [Likely].
- Anything works at this size; the point is the s + s observation [Certain].

**Common wrong turn here:** checking only that the two strings have the same letters.

## 2. Contract
- **Input:** `s`, `goal`.
- **Output:** `True` if some number of left rotations of s equals goal [Certain].
- **Edge cases the output must handle:**
  - different lengths (False);
  - zero rotations (s == goal);
  - repeated characters.

**Common wrong turn here:** forgetting the length check, so "aa" looks like a rotation of "a" via `"a" in "aa"`.

## 3. Brute force
Try every rotation `s[k:] + s[:k]` and compare. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** rotating only once.

## 4. Target complexity
O(n) with a linear matcher on s + s [Certain].

**Common wrong turn here:** sorting the characters.

## 5. Redundancy
> Building every rotation separately repeats the same characters, though every rotation of s appears as a length-n substring of s + s, so a single substring search covers all of them.

**Common wrong turn here:** "rotations repeat" without s + s.

## 6. Tool and invariant
> goal is a rotation of s exactly when the lengths are equal and goal occurs in s + s.

**Common wrong turn here:** omitting the length equality.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If the lengths differ, return False.
2. Search goal in s + s (KMP or the built-in).
3. Return the result.

| Input | Expected | What it catches |
|---|---|---|
| `s = "abcde", goal = "cdeab"` | `True` | the ordinary case |
| `s = "abcde", goal = "abced"` | `False` | same letters, not a rotation |
| `s = "a", goal = "a"` | `True` | zero rotations |
| `s = "ab", goal = "abc"` | `False` | different lengths |
| `s = "aa", goal = "a"` | `False` | shorter goal inside s + s |

**Common wrong turn here:** no unequal-length test.

## If you got stuck
- **At step 3:** a comprehension gap. Write all rotations of "abcde".
- **At step 5:** the real algorithmic difficulty here is small: all rotations live inside s + s.
- **At step 7:** an implementation problem. Length check first.
