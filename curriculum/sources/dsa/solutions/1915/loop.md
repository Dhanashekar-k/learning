# 1915. Number of Wonderful Substrings: model 7-step loop

[LeetCode 1915](https://leetcode.com/problems/number-of-wonderful-substrings/) · Test 6, cold · Best tool: counting prefix parity masks (Days 6 and 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(word) ≤ 10^5; letters a to j only [Likely].
- O(n^2) substrings is 5·10^9: too slow. Counting prefix masks is O(10 n) [Certain].

**Common wrong turn here:** counting only substrings with zero odd letters.

## 2. Contract
- **Input:** `word`.
- **Output:** the number of non-empty substrings in which at most one letter appears an odd number of times (each occurrence position counted separately) [Certain].
- **Edge cases the output must handle:**
  - single letters (always wonderful);
  - all equal letters (every substring);
  - all distinct letters (only singles).

**Common wrong turn here:** counting distinct substrings instead of positions.

## 3. Brute force
For each start, extend the end with a running parity mask; count masks with at most one bit set. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** checking "exactly one odd letter" only.

## 4. Target complexity
O(10 n) time, O(1024) space [Certain].

**Common wrong turn here:** storing indices per mask.

## 5. Redundancy
> Each start rescans the word, though a substring's parity mask is the XOR of two prefix masks, so for each prefix the number of earlier prefixes that make it wonderful is the count of the same mask plus the counts of the 10 masks differing in one bit.

**Common wrong turn here:** "scans repeat" without counting prefix masks.

## 6. Tool and invariant
> Keep `cnt[mask]` over the prefixes seen so far (cnt[0] = 1 for the empty prefix); at each new prefix mask m, add `cnt[m] + Σ cnt[m ^ (1 << b)]` for b in 0..9, then increment cnt[m].

**Common wrong turn here:** incrementing cnt[m] before counting, which pairs a prefix with itself (an empty substring).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `cnt = [0] · 1024`, `cnt[0] = 1`, `mask = 0`.
2. For each letter: flip its bit; add the 11 counts; increment cnt[mask].
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `word = "aba"` | `4` | the ordinary case |
| `word = "aabb"` | `9` | even and one-odd substrings |
| `word = "he"` | `2` | two different letters |
| `word = "a"` | `1` | one letter |
| `word = "aaaa"` | `10` | every substring |
| `word = "abcd"` | `4` | only singles |

**Common wrong turn here:** no all-distinct test.

## If you got stuck
- **At step 3:** a comprehension gap. List the four wonderful substrings of "aba".
- **At step 5:** the real algorithmic difficulty. At most one odd letter means the two prefix masks differ in at most one bit.
- **At step 7:** an implementation problem. Count before incrementing; seed the empty prefix.
