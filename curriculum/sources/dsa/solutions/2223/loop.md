# 2223. Sum of Scores of Built Strings: model 7-step loop

[LeetCode 2223](https://leetcode.com/problems/sum-of-scores-of-built-strings/) · Day 37, optional · Tools allowed: Days 1 to 37 (prefix function, rolling hash and Z, Day 37)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ n ≤ 10^5 [Likely].
- The Z-function gives every suffix's longest common prefix with s in O(n) [Certain].

**Common wrong turn here:** comparing each suffix with s character by character (O(n²) on 'aaaa…').

## 2. Contract
- **Input:** `s`.
- **Output:** Σ over suffixes of the length of their longest common prefix with s [Certain].
- **Edge cases the output must handle:**
  - one character;
  - all equal (n(n + 1)/2);
  - no repeats (n).

**Common wrong turn here:** leaving out the full string's own score n.

## 3. Brute force
Compare each suffix with s directly. Time O(n²), space O(1) [Certain].

**Common wrong turn here:** starting comparisons at the wrong offset.

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** O(n log n) with hashing and binary search per suffix.

## 5. Redundancy
> Direct comparison re-reads characters already known to match from an earlier suffix, though the Z-box [l, r) lets z[i] start from min(r − i, z[i − l]).

**Common wrong turn here:** not naming the Z-box reuse.

## 6. Tool and invariant
> [l, r) is the rightmost segment known to equal a prefix of s; inside it z[i] ≥ min(r − i, z[i − l]), and only extension past r compares new characters.

**Common wrong turn here:** setting z[0] to 0 and forgetting to add n.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Z-function with the Z-box.
2. Sum z[1:].
3. Add n.

| Input | Expected | What it catches |
|---|---|---|
| `s = "babab"` | `9` | the ordinary case |
| `s = "azbazbzaz"` | `14` | longer |
| `s = "a"` | `1` | one character |
| `s = "aaa"` | `6` | all equal |

**Common wrong turn here:** no all-equal test.

## If you got stuck
- **At step 3:** a comprehension gap. Compute each suffix's score for 'babab'.
- **At step 5:** the real algorithmic difficulty. What do you already know inside a matched segment?
- **At step 7:** an implementation problem. Add n for the full string.
