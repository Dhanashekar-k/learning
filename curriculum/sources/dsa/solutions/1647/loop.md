# 1647. Minimum Deletions to Make Character Frequencies Unique: model 7-step loop

[LeetCode 1647](https://leetcode.com/problems/minimum-deletions-to-make-character-frequencies-unique/) · Test 5, cold · Best tool: counting plus greedy (Days 3 and 32).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- 1 ≤ len(s) ≤ 10^5, lowercase [Likely].
- At most 26 distinct frequencies; after counting, the work is O(26 log 26) [Certain].

**Common wrong turn here:** deleting whole letters whenever frequencies clash.

## 2. Contract
- **Input:** `s`.
- **Output:** the fewest characters to delete so that no two letters still present have the same frequency [Certain].
- **Edge cases the output must handle:**
  - frequencies already unique (0);
  - all letters with the same frequency;
  - frequencies pushed down to 0 (a letter disappearing is allowed).

**Common wrong turn here:** treating frequency 0 as needing to be unique.

## 3. Brute force
For every letter choose a new frequency from 0 to its count, keep choices where the non-zero frequencies are distinct, and minimise deletions. Time O(∏(count + 1)), space O(26) [Certain].

**Common wrong turn here:** only allowing deletions of one letter.

## 4. Target complexity
O(n + 26 log 26) [Certain].

**Common wrong turn here:** simulating deletions on the string.

## 5. Redundancy
> Searching all frequency choices ignores that, processing frequencies from largest to smallest, each one should be lowered only to just below the previous kept frequency (or to 0), which is forced and optimal.

**Common wrong turn here:** "choices are many" without the descending-order argument.

## 6. Tool and invariant
> Sort counts descending and keep `allowed` = the largest frequency still free; each count c becomes `min(c, allowed)`, costing the difference, and `allowed` becomes that value minus 1 (never below 0).

**Common wrong turn here:** letting `allowed` go negative.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Count letters; sort counts descending.
2. `allowed = inf`; for each c: `keep = min(c, allowed)`, add `c − keep`, `allowed = max(keep − 1, 0)`.
3. Return the total.

| Input | Expected | What it catches |
|---|---|---|
| `s = "aab"` | `0` | already unique |
| `s = "aaabbbcc"` | `2` | the ordinary case |
| `s = "ceabaacb"` | `2` | several clashes |
| `s = "a"` | `0` | one letter |
| `s = "abcabc"` | `3` | a letter pushed to 0 |
| `s = "bbcebab"` | `2` | ties at the bottom |

**Common wrong turn here:** no test where a frequency must drop to 0.

## If you got stuck
- **At step 3:** a comprehension gap. In "aaabbbcc", what frequencies remain after two deletions?
- **At step 5:** the real algorithmic difficulty. Process frequencies from the top; each one goes just under the previous.
- **At step 7:** an implementation problem. Clamp allowed at 0.
