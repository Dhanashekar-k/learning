# 1405. Longest Happy String: model 7-step loop

[LeetCode 1405](https://leetcode.com/problems/longest-happy-string/) · Day 20, mixed (unlabelled practice) · Best tool: greedy with a max-heap, taught on Day 18.

Constraint figures are quoted from memory of the problem page [Likely]; the reasoning holds for any values of that size.

## 1. Constraints
- Counts a, b, c from 0 to 100 with a + b + c ≥ 1 [Likely].
- Searching all strings is exponential; a greedy that picks one letter per step is O(a + b + c) [Certain].

**Common wrong turn here:** placing all of the most frequent letter first and then trying to fix the triples.

## 2. Contract
- **Input:** counts a, b, c.
- **Output:** any longest string using at most a `a`s, b `b`s and c `c`s with no `"aaa"`, `"bbb"` or `"ccc"` substring; any longest answer is accepted [Certain].
- **Edge cases the output must handle:**
  - only one letter available (at most two of it);
  - one letter much more frequent than the others;
  - balanced counts (all letters used).

**Common wrong turn here:** returning a valid but shorter string.

## 3. Brute force
Exact search: from a state (remaining counts, last letter, how many times it repeats at the end), try each allowed letter and keep the longest completion, memoising states. Time O(a·b·c) states times 3, space likewise [Certain].

**Common wrong turn here:** a search without memoisation, which explodes even at small counts.

## 4. Target complexity
O(a + b + c) [Certain].

**Common wrong turn here:** sorting the counts once and never again.

## 5. Redundancy
> The exact search explores every choice at every step, though the letter with the most remaining copies is always the best choice unless it would make a triple, in which case the second most remaining is.

**Common wrong turn here:** "too many strings" without the greedy rule.

## 6. Tool and invariant
> Each step, take the letter with the most remaining copies; if the string already ends with two of it, take the next most remaining instead (stop if there is none); using up the largest pile first keeps the others available as separators.

**Common wrong turn here:** stopping when the top letter is blocked even though another letter could be placed.

## 7. Plan and adversarial tests
Plan, derived from the invariant:
1. Max-heap of `(−count, letter)` for positive counts.
2. Pop the top; if it would make a triple, pop the second (stop if none), place it, and push the first back.
3. Place the chosen letter, decrement it, push it back if any remain; repeat.

| Input | Expected | What it catches |
|---|---|---|
| `a = 1, b = 1, c = 7` | `"ccaccbcc"` | one dominant letter |
| `a = 7, b = 1, c = 0` | `"aabaa"` | the separator runs out |
| `a = 0, b = 0, c = 1` | `"c"` | one letter, one copy |
| `a = 2, b = 2, c = 1` | `"aabbc"` | everything usable |
| `a = 4, b = 0, c = 0` | `"aa"` | one letter only |

**Common wrong turn here:** comparing to one exact string; the checker accepts any valid string of maximum length.

## If you got stuck
- **At step 3:** a comprehension gap. Build the longest string for `a = 7, b = 1` by hand.
- **At step 5:** the real algorithmic difficulty. Spend the biggest pile first, but never three in a row.
- **At step 7:** an implementation problem. When the top is blocked, use the second and put the top back.
