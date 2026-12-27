# 1544. Make The String Great: model 7-step loop

[LeetCode 1544](https://leetcode.com/problems/make-the-string-great/) · Day 8, optional · Tools allowed: Days 1 to 8 (stacks, Day 8)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 100; English letters [Likely].
- A stack makes it O(n) [Certain].

**Common wrong turn here:** removing only one pair per pass and stopping.

## 2. Contract
- **Input:** `s`.
- **Output:** s after repeatedly deleting adjacent pairs that are the same letter in different cases [Certain].
- **Edge cases the output must handle:**
  - everything cancels ("");
  - same case pairs ('aa' stays);
  - cascading removals.

**Common wrong turn here:** removing equal letters of the same case.

## 3. Brute force
Scan for the first bad pair, delete it, restart. Time O(n^2), space O(n) [Certain].

**Common wrong turn here:** restarting after the deletion point only.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Restarting from the left after each deletion repeats the scan, though a deletion can only expose a new pair at the junction, which is the top of a stack of kept letters.

**Common wrong turn here:** not naming the junction.

## 6. Tool and invariant
> The stack holds the reduced form of the processed prefix; the next letter cancels the top when they are the same letter in opposite cases (their codes differ by 32).

**Common wrong turn here:** comparing lower() values without checking that the cases differ.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Empty stack.
2. Pop when c and the top differ by 32 in code; else push.
3. Join.

| Input | Expected | What it catches |
|---|---|---|
| `s = "leEeetcode"` | `"leetcode"` | the ordinary case |
| `s = "abBAcC"` | `""` | everything cancels |
| `s = "s"` | `"s"` | one letter |
| `s = "aa"` | `"aa"` | same case stays |

**Common wrong turn here:** no same-case test.

## If you got stuck
- **At step 3:** a comprehension gap. Reduce 'abBAcC' by hand.
- **At step 5:** the real algorithmic difficulty. Where can a new bad pair appear after a deletion?
- **At step 7:** an implementation problem. Check that the cases differ.
