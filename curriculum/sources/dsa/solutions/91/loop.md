# 91. Decode Ways: model 7-step loop

[LeetCode 91](https://leetcode.com/problems/decode-ways/) · Day 35, coverage set · Tools allowed: Days 1 to 35 (1-D DP, Day 29).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 100; digits only, possibly with leading zeros; the answer fits a 32-bit integer [Likely].
- Plain recursion is exponential (Fibonacci growth on "111…1"); O(n) DP [Certain].

**Common wrong turn here:** treating "0" as decodable on its own.

## 2. Contract
- **Input:** `s`, a digit string; "1" to "26" map to letters.
- **Output:** the number of ways to split s into pieces "1"–"26" (no piece with a leading zero) [Certain].
- **Edge cases the output must handle:**
  - a leading zero (0 ways);
  - "10" and "20" (zero must pair with the previous digit);
  - "30" or "00" anywhere (0 ways).

**Common wrong turn here:** accepting "06" as the two-digit piece 6.

## 3. Brute force
`ways(i)`: take one digit if it is not "0", and two digits if they form 10..26; recurse. Time O(φ^n), space O(n) [Certain].

**Common wrong turn here:** allowing a two-digit piece starting with 0.

## 4. Target complexity
O(n) time, O(1) space [Certain].

**Common wrong turn here:** building all decodings as strings.

## 5. Redundancy
> The recursion re-counts the decodings of the same suffix many times, though that count depends only on where the suffix starts, so the last two counts suffice.

**Common wrong turn here:** "branches repeat" without naming the position as the state.

## 6. Tool and invariant
> After reading i characters, `cur` = decodings of `s[:i]` and `prev` = decodings of `s[:i − 1]`; the next count is `cur` if `s[i] != "0"` plus `prev` if `s[i − 1 : i + 1]` is between "10" and "26".

**Common wrong turn here:** forgetting that both terms can be zero, which must propagate a 0.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `prev, cur = 1, (1 if s[0] != "0" else 0)`.
2. For each later index, compute the new count from the two rules.
3. Return `cur`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "226"` | `3` | the ordinary case |
| `s = "12"` | `2` | two ways |
| `s = "06"` | `0` | leading zero |
| `s = "10"` | `1` | zero pairs with 1 |
| `s = "2101"` | `1` | zeros in the middle |
| `s = "1230"` | `0` | "30" is not decodable |

**Common wrong turn here:** no test with a zero that cannot pair.

## If you got stuck
- **At step 3:** a comprehension gap. List the decodings of "226".
- **At step 5:** the real algorithmic difficulty here is small: split by the last piece (one or two digits).
- **At step 7:** an implementation problem. Check the one-digit and two-digit rules separately.
