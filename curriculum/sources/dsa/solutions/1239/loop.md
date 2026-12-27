# 1239. Maximum Length of a Concatenated String with Unique Characters: model 7-step loop

[LeetCode 1239](https://leetcode.com/problems/maximum-length-of-a-concatenated-string-with-unique-characters/) · Day 20, core · Tools allowed: Days 1 to 20 (backtracking over subsets, Day 19; bit masks are a convenience here, taught fully on Day 36).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Up to 16 strings, each up to 26 lowercase letters [Likely].
- 2^16 = 65536 subsets: enumerating them is fine; the work per subset must be small (sets or 26-bit masks) [Certain].

**Common wrong turn here:** concatenating real strings for every subset and checking uniqueness character by character, which multiplies the work by 26 · 16.

## 2. Contract
- **Input:** `arr`.
- **Output:** the maximum length of a concatenation of a subsequence of `arr` (order kept, though order does not affect the answer) whose characters are all distinct [Certain].
- **Edge cases the output must handle:**
  - a string with a repeated letter inside it (never usable);
  - no usable string (0);
  - one string of all 26 letters.

**Common wrong turn here:** using a string that already repeats a letter on its own.

## 3. Brute force
Try every subset; concatenate and keep it if all characters are distinct. Time O(2^n · 26n), space O(26n) [Certain].

**Common wrong turn here:** forgetting the empty subset (answer 0).

## 4. Target complexity
O(2^n) with O(1) work per subset via bit masks [Certain].

**Common wrong turn here:** expecting a polynomial greedy; choosing long strings first fails.

## 5. Redundancy
> The brute force rebuilds and rescans each concatenation, though a string's letters fit in a 26-bit mask, so "no shared letters" is one AND and joining is one OR.

**Common wrong turn here:** "subsets are many" when the real waste is the per-subset work.

## 6. Tool and invariant
> Backtracking over the strings with the current letter mask: skip strings with an internal duplicate; at index i either skip `arr[i]` or, if its mask does not overlap the current one, add it; the answer is the largest popcount reached.

**Common wrong turn here:** treating a self-repeating string's mask as valid (its bit count is less than its length).

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Convert each string to a mask; drop those whose bit count differs from their length.
2. `go(i, mask)`: update the best with `popcount(mask)`; for j ≥ i with `masks[j] & mask == 0`, `go(j + 1, mask | masks[j])`.
3. Return the best.

| Input | Expected | What it catches |
|---|---|---|
| `arr = ["un", "iq", "ue"]` | `4` | the ordinary case |
| `arr = ["cha", "r", "act", "ers"]` | `6` | the longest pair is not obvious |
| `arr = ["abcdefghijklmnopqrstuvwxyz"]` | `26` | the full alphabet |
| `arr = ["aa", "bb"]` | `0` | strings that repeat a letter internally |
| `arr = ["a", "b", "ab"]` | `2` | two ways to reach the same length |

**Common wrong turn here:** no test with an internally repeated string.

## If you got stuck
- **At step 3:** a comprehension gap. For the second test, list the compatible pairs.
- **At step 5:** the real algorithmic difficulty. Represent each string by its letter set; then it is subset enumeration with a disjointness check.
- **At step 7:** an implementation problem. Filter invalid strings first; compare masks with AND.
