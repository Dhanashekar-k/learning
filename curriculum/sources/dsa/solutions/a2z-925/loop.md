# Number of Substrings Containing All Three Characters: model 7-step loop

[Number of Substrings Containing All Three Characters (LeetCode 1358, Striver A2Z item)](https://leetcode.com/problems/number-of-substrings-containing-all-three-characters/) · Day 5, optional · Tools allowed: Days 1 to 5 (sliding window, Day 5)

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 3 ≤ len(s) ≤ 5·10^4; only 'a', 'b', 'c' [Likely].
- All substrings are O(n^2) = 2.5·10^9 characters to check: too slow; a window or last-seen indices give O(n) [Certain].

**Common wrong turn here:** counting only minimal substrings.

## 2. Contract
- **Input:** `s`.
- **Output:** the number of substrings containing at least one 'a', one 'b' and one 'c' [Certain].
- **Edge cases the output must handle:**
  - exactly 'abc' (1);
  - a character missing entirely (0);
  - long runs of one character.

**Common wrong turn here:** counting distinct substrings instead of positions.

## 3. Brute force
For every start, extend until all three appear; then every longer end also works, so add n − j. Time O(n^2), space O(1) [Certain].

**Common wrong turn here:** checking each substring from scratch (O(n^3)).

## 4. Target complexity
O(n) [Certain].

**Common wrong turn here:** nothing faster.

## 5. Redundancy
> Each start rescans to find where all three letters first appear, though for each end r the valid starts are exactly 0..min(last['a'], last['b'], last['c']), counted in O(1).

**Common wrong turn here:** not naming the last-seen indices.

## 6. Tool and invariant
> For end r, a substring s[l..r] contains all three letters exactly when l ≤ min of their last positions up to r, so it contributes min(last) + 1 (0 if a letter is unseen).

**Common wrong turn here:** adding min(last) instead of min(last) + 1.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. last = {a: −1, b: −1, c: −1}.
2. For each r, update last[s[r]] and add min(last.values()) + 1.
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `s = "abcabc"` | `10` | the ordinary case |
| `s = "aaacb"` | `3` | late completion |
| `s = "abc"` | `1` | minimal |
| `s = "aabb"` | `0` | missing letter |

**Common wrong turn here:** no missing-letter test.

## If you got stuck
- **At step 3:** a comprehension gap. List the valid substrings ending at index 2 of 'abcabc'.
- **At step 5:** the real algorithmic difficulty. For a fixed end, which starts work?
- **At step 7:** an implementation problem. Unseen letters keep min at −1, adding 0.
