# 93. Restore IP Addresses: model 7-step loop

[LeetCode 93](https://leetcode.com/problems/restore-ip-addresses/) · Day 20, core · Tools allowed: Days 1 to 20 (backtracking with pruning, Day 20).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Length 1 to 20, digits only [Likely].
- An address has exactly 4 parts of 1 to 3 digits, so at most 3^4 = 81 length patterns exist; anything longer than 12 or shorter than 4 digits has no answer [Certain].

**Common wrong turn here:** searching without the length bounds, exploring hopeless splits of a 20-digit string.

## 2. Contract
- **Input:** a digit string `s`.
- **Output:** every valid address formed by inserting three dots (no digits removed or reordered), any order; each part is 0 to 255 with no leading zero unless the part is exactly `0` [Certain].
- **Edge cases the output must handle:**
  - leading zeros (`"01"` invalid, `"0"` valid);
  - parts above 255;
  - too short or too long input (`[]`).

**Common wrong turn here:** accepting `"00"` or `"01"` as parts.

## 3. Brute force
Try every choice of three dot positions among the n − 1 gaps and validate the four parts. Time O(n^3), space O(1) besides the output [Certain].

**Common wrong turn here:** allowing a dot at the very start or end, which makes an empty part.

## 4. Target complexity
O(1): at most 81 patterns, each checked in constant time [Certain].

**Common wrong turn here:** treating this as exponential backtracking with no bound.

## 5. Redundancy
> The brute force tries dot positions that make parts longer than three digits, though each part has 1 to 3 digits and the remaining characters must fit in the remaining parts, so only a handful of splits are ever possible.

**Common wrong turn here:** "too many splits" without the 1-to-3-digit bound.

## 6. Tool and invariant
> Backtrack over parts: with k parts placed and the rest `s[i:]`, try lengths 1 to 3 for part k + 1 if it is valid and the remaining length fits `[parts left, 3 · parts left]`; record when 4 parts consume the whole string.

**Common wrong turn here:** checking the remaining-length bound only at the end.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `go(i, parts)`: if 4 parts and `i == n`, record the dotted string.
2. If 4 parts or the rest cannot fit, return.
3. For length 1 to 3: take `s[i:i+len]`; skip if it has a leading zero (length > 1) or exceeds 255; recurse.

| Input | Expected | What it catches |
|---|---|---|
| `s = "25525511135"` | `["255.255.11.135", "255.255.111.35"]` | the ordinary case |
| `s = "0000"` | `["0.0.0.0"]` | zeros |
| `s = "101023"` | `["1.0.10.23", "1.0.102.3", "10.1.0.23", "10.10.2.3", "101.0.2.3"]` | many answers |
| `s = "1111"` | `["1.1.1.1"]` | the minimum length |
| `s = "123"` | `[]` | too short |
| `s = "010010"` | `["0.10.0.10", "0.100.1.0"]` | leading zeros |

**Common wrong turn here:** no leading-zero test.

## If you got stuck
- **At step 3:** a comprehension gap. Place three dots in `"1111"` by hand and see that only one placement works.
- **At step 5:** the real algorithmic difficulty here is small: parts have 1 to 3 digits, so the search is tiny.
- **At step 7:** an implementation problem. Validate leading zeros and the 255 limit, and prune on the remaining length.
