# 344. Reverse String: model 7-step loop

[LeetCode 344](https://leetcode.com/problems/reverse-string/) · Day 15, optional · Tools allowed: Days 1 to 15 (recursion, Day 15; sorting, Day 13)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5; printable ASCII characters in a list [Likely].
- In place with O(1) extra memory [Likely].

**Common wrong turn here:** returning a reversed copy (the function must modify s and return nothing).

## 2. Contract
- **Input:** `s`, a list of characters, modified in place.
- **Output:** nothing; s is reversed [Certain].
- **Edge cases the output must handle:**
  - one character;
  - even length;
  - odd length.

**Common wrong turn here:** assigning `s = s[::-1]`, which rebinds the name only.

## 3. Brute force
Recursion: swap the ends, then reverse the inside recursively. Time O(n), space O(n) recursion depth [Certain].

**Common wrong turn here:** recursion depth n / 2 = 5·10^4 exceeds Python's default limit.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> The recursion keeps n / 2 frames only to remember which pair comes next, though two indices moving inward hold the same information.

**Common wrong turn here:** not naming what the stack frames store.

## 6. Tool and invariant
> Everything outside [i, j] is already in its final place; swap s[i] and s[j] and move inward.

**Common wrong turn here:** looping while i ≤ j (harmless) or over the whole list (reverses twice).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. i, j = 0, n − 1.
2. Swap and move inward while i < j.
3. Return nothing.

| Input | Expected | What it catches |
|---|---|---|
| `s = ["h", "e", "l", "l", "o"]` | `["o", "l", "l", "e", "h"]` | odd length |
| `s = ["H", "a", "n", "n", "a", "h"]` | `["h", "a", "n", "n", "a", "H"]` | even length |
| `s = ["x"]` | `["x"]` | one character |
| `s = ["a", "b"]` | `["b", "a"]` | two characters |

**Common wrong turn here:** no one-character test.

## If you got stuck
- **At step 3:** a comprehension gap. Swap the ends of ['h', 'e', 'l', 'l', 'o'] step by step.
- **At step 5:** the real algorithmic difficulty. What does each recursive frame remember?
- **At step 7:** an implementation problem. Stop when the indices meet.
