# 2222. Number of Ways to Select Buildings: model 7-step loop

[LeetCode 2222](https://leetcode.com/problems/number-of-ways-to-select-buildings/) · Day 47 (simulation) · Tools allowed: Days 1 to 47 (prefix counts, Day 6; counting subsequences with DP, Day 30).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 3 ≤ len(s) ≤ 10^5; s is a binary string; the answer can exceed 32 bits (up to about 1.6·10^14) [Likely].
- Triples are O(n^3); a middle-element count is O(n) [Certain].

**Common wrong turn here:** taking the answer modulo something (none is asked).

## 2. Contract
- **Input:** `s`.
- **Output:** the number of index triples i < j < k with s[i] ≠ s[j] and s[j] ≠ s[k], i.e. patterns "010" or "101" [Certain].
- **Edge cases the output must handle:**
  - all equal characters (0);
  - exactly three characters;
  - long alternating strings (large answer).

**Common wrong turn here:** counting contiguous substrings instead of subsequences.

## 3. Brute force
Try every triple. Time O(n^3), space O(1) [Certain].

**Common wrong turn here:** requiring s[i] ≠ s[k], which is not a condition.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** O(n^2) by fixing two indices.

## 5. Redundancy
> The triples loop recounts the same outer choices for each middle, though for a fixed middle j the valid triples number (opposite characters before j) × (opposite characters after j).

**Common wrong turn here:** "triples overlap" without fixing the middle.

## 6. Tool and invariant
> Scan j with counts of 0s and 1s seen before j; the after-counts are totals minus before-counts minus s[j]; add before[opposite] · after[opposite].

**Common wrong turn here:** including s[j] in the after-count.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Totals of 0s and 1s.
2. Scan j, using before-counts and derived after-counts.
3. Update the before-count of s[j] after using it.

| Input | Expected | What it catches |
|---|---|---|
| `s = "001101"` | `6` | the ordinary case |
| `s = "11100"` | `0` | no alternation possible |
| `s = "010"` | `1` | minimum length |
| `s = "000"` | `0` | all equal |
| `s = "0101"` | `2` | both patterns, but not every triple |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. List the six triples of the first test.
- **At step 5:** the real algorithmic difficulty here is small: fix the middle.
- **At step 7:** an implementation problem. Exclude s[j] from both sides.
