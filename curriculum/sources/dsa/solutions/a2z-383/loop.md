# Reverse a String I: model 7-step loop

[Reverse a String I (takeUforward, Striver A2Z item)](https://takeuforward.org/practice/dsa/reverse-a-string-i?category=basic-recursion&source=strivers-a2z-dsa-sheet) · Day 15, optional · Tools allowed: Days 1 to 15 (recursion, Day 15; sorting, Day 13)

The input format, limits and method name are from memory of the classic version and were not checked against the site [Unclear]; the reasoning holds for any values of that size.

Signature chosen here: `reverseString(self, s)` taking a list of characters and reversing it in place [Unclear].

## 1. Constraints
- 1 ≤ n ≤ 10^4 or so [Unclear].
- n / 2 swaps [Certain].

**Common wrong turn here:** recursing one character at a time with string concatenation (O(n^2)).

## 2. Contract
- **Input:** `s`, a list of characters.
- **Output:** nothing; s is reversed [Certain].
- **Edge cases the output must handle:**
  - one character;
  - even length;
  - odd length.

**Common wrong turn here:** returning a new string.

## 3. Brute force
Recursion that swaps the ends and recurses on the middle. Time O(n), space O(n) stack [Certain].

**Common wrong turn here:** no stopping condition when the indices cross.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> The recursion's frames only remember the next pair to swap, which two indices can hold.

**Common wrong turn here:** not naming what the frames store.

## 6. Tool and invariant
> Everything outside [i, j] is final; swap and move inward.

**Common wrong turn here:** moving only one index.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. i, j = 0, n − 1.
2. Swap while i < j.
3. Return nothing.

| Input | Expected | What it catches |
|---|---|---|
| `s = ["a", "b", "c"]` | `["c", "b", "a"]` | odd length |
| `s = ["a", "b"]` | `["b", "a"]` | even length |
| `s = ["z"]` | `["z"]` | one character |
| `s = ["a", "a", "b"]` | `["b", "a", "a"]` | duplicates |

**Common wrong turn here:** no one-character test.

## If you got stuck
- **At step 3:** a comprehension gap. Reverse ['a', 'b', 'c'] by hand.
- **At step 5:** the real algorithmic difficulty. What does each frame remember?
- **At step 7:** an implementation problem. Stop when i meets j.
