# 76. Minimum Window Substring: model 7-step loop

[LeetCode 76](https://leetcode.com/problems/minimum-window-substring/) · Day 7, coverage set · Tools allowed: Days 1 to 7 (variable-size sliding window with counts).

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- |s| = m and |t| = n, both between 1 and 10^5; upper- and lowercase English letters; the answer, when it exists, is unique [Likely].
- Checking every substring is O(m^2) windows: impossible. The follow-up asks for O(m + n) [Likely].

**Common wrong turn here:** treating uppercase and lowercase as the same letter.

## 2. Contract
- **Input:** strings `s` and `t`.
- **Output:** the shortest substring of `s` that contains every character of `t` with at least its multiplicity; `""` if none [Certain].
- **Edge cases the output must handle:**
  - `t` has repeated letters (`t = "aa"` needs two a's);
  - no valid window: `""`;
  - the whole of `s` is the answer;
  - `t` longer than `s`.

**Common wrong turn here:** requiring only the set of letters of `t`, ignoring multiplicity.

## 3. Brute force
For every start, extend to the right with counts until the window covers `t`; keep the shortest. Time O(m^2) (times the alphabet if coverage is rechecked naively), space O(alphabet) [Certain].

**Common wrong turn here:** rechecking coverage by comparing full count tables at every step without noticing the extra factor.

## 4. Target complexity
O(m + n) [Certain].

**Common wrong turn here:** binary-searching the window length (O(m log m · alphabet)); it works but is slower and harder.

## 5. Redundancy
> The brute force rechecks the counts of every substring from scratch, though once a window covers `t`, moving its left edge right is the only way to make it shorter, and moving its right edge is the only way to regain coverage.

**Common wrong turn here:** saying "it recounts letters" without the two monotone moves that make one pass enough.

## 6. Tool and invariant
> Keep `need[c]`, the count of c still required, and `missing`, the total still required; extend right, and whenever `missing == 0` shrink from the left while coverage holds, so each valid stop is the shortest covering window ending at that right edge.

**Common wrong turn here:** decrementing `missing` for every character entering the window, including characters `t` does not need or already has enough of.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. `need = Counter(t)`, `missing = len(t)`, `l = 0`, best window empty.
2. For each `r`: if `need[s[r]] > 0`, decrement `missing`; decrement `need[s[r]]` (it may go negative: a surplus).
3. While `missing == 0`: record `[l, r]` if shorter; then put `s[l]` back (`need[s[l]] += 1`); if that makes it positive, increment `missing`; advance `l`.
4. Return the best window or `""`.

| Input | Expected | What it catches |
|---|---|---|
| `s = "ADOBECODEBANC", t = "ABC"` | `"BANC"` | the ordinary case |
| `s = "a", t = "a"` | `"a"` | the whole string |
| `s = "a", t = "aa"` | `""` | multiplicity cannot be met |
| `s = "ab", t = "b"` | `"b"` | the answer at the end |
| `s = "bba", t = "ab"` | `"ba"` | shrinking past a surplus letter |
| `s = "aaflslflsldkalskaaa", t = "aaa"` | `"aaa"` | repeated letters in `t` |

**Common wrong turn here:** recording the window after shrinking one step too far (record first, then remove `s[l]`).

## If you got stuck
- **At step 3:** a comprehension gap. Underline "every character of t, including duplicates" and "substring"; write the counts `t` needs.
- **At step 5:** the real algorithmic difficulty. It is the Day 5 window with a coverage condition: coverage is monotone in both edges, so the two pointers never move back.
- **At step 7:** an implementation problem. Let `need` go negative for surplus letters, and change `missing` only when a count crosses zero.
