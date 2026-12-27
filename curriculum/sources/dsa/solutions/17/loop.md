# 17. Letter Combinations of a Phone Number: model 7-step loop

[LeetCode 17](https://leetcode.com/problems/letter-combinations-of-a-phone-number/) · Day 19, core · Tools allowed: Days 1 to 19 (backtracking, Day 19).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 0 to 4 digits, each from 2 to 9 [Likely].
- At most 4^4 = 256 strings; any enumeration is fine [Certain].

**Common wrong turn here:** returning `[""]` for empty input; the expected answer is `[]`.

## 2. Contract
- **Input:** a digit string.
- **Output:** every string formed by picking one letter per digit from the phone keypad mapping (7 and 9 have four letters), in any order [Certain].
- **Edge cases the output must handle:**
  - empty input (`[]`);
  - one digit;
  - digits with four letters.

**Common wrong turn here:** giving 7 or 9 only three letters.

## 3. Brute force
Treat the choice as a mixed-radix counter: for each combination number from 0 to the product of the letter counts minus 1, decode one letter per digit. Time O(L · 4^L), space O(L · 4^L) [Certain].

**Common wrong turn here:** nested loops hard-coded for exactly four digits.

## 4. Target complexity
O(L · 4^L), the output size [Certain].

**Common wrong turn here:** trying to avoid building each string; the output requires them.

## 5. Redundancy
> Decoding each combination number recomputes every letter from scratch, though consecutive strings share prefixes, and a depth-first build extends one shared prefix a letter at a time.

**Common wrong turn here:** claiming the brute force is asymptotically slow; it is not, the backtracking form is just the reusable pattern.

## 6. Tool and invariant
> Backtracking over digit positions: `path` holds one letter for each of the first i digits; for each letter of digit i, append it, recurse to i + 1, pop; at i = L record the joined string.

**Common wrong turn here:** recording at i = L without the empty-input guard, which yields `[""]`.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. If `digits` is empty, return `[]`.
2. `go(i)`: if `i == len(digits)` record `"".join(path)`; else for each letter of `digits[i]`: append, `go(i + 1)`, pop.
3. `go(0)`; return the records.

| Input | Expected | What it catches |
|---|---|---|
| `digits = "23"` | `["ad", "ae", "af", "bd", "be", "bf", "cd", "ce", "cf"]` | the ordinary case |
| `digits = ""` | `[]` | empty input |
| `digits = "2"` | `["a", "b", "c"]` | one digit |
| `digits = "9"` | `["w", "x", "y", "z"]` | a four-letter digit |
| `digits = "79"` | `["pw", "px", "py", "pz", "qw", "qx", "qy", "qz", "rw", "rx", "ry", "rz", "sw", "sx", "sy", "sz"]` | two four-letter digits |

**Common wrong turn here:** no empty-input test.

## If you got stuck
- **At step 3:** a comprehension gap. Write the keypad letters for 2 to 9.
- **At step 5:** the real algorithmic difficulty here is small: one choice per digit, depth first.
- **At step 7:** an implementation problem. Guard the empty input and join the path at the leaf.
